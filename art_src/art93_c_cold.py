# 0.92.2 new card pictures: the Frostpeak Tundra (Snow Hare, Frost Lynx, Tusk Seal, Ice Golem, Woolly Yak, Rime Wisp, Snowcap Penguin,
# Winter Elk).
import math
import numpy as np
from art93_kit import *          # noqa: F401,F403
from art93_scenes import *       # noqa: F401,F403
from art93_c_a import eye_px, INK, WHITE, PAL_STEP
from art93_c_meadow import dust_puffs, sock, stag_core, antlers
from art93_c_dry import golem_core


def snowdrift_fg(s, f, mood, seed=3):
    pt = Painter(seed=seed, outline=False, amb=0.5)
    sn = ramp('snow', None)
    for (x, y, rx) in [(10, 106, 22), (120, 106, 24), (64, 112, 30)]:
        pt.add(ell(x, y, rx, rx * 0.35), sn[2:], thick=4, seam=False, cast=False)
    s.over(pt.render())


def falling_snow(s, mood, n=50, seed=4):
    rng = np.random.RandomState(seed)
    for i in range(n):
        x = rng.uniform(0, 134); y = rng.uniform(-22, 104)
        s.fill((np.abs(s.xx - x) < 0.6) & (np.abs(s.yy - y) < 0.6), C('snow', 7))


# ===================================================================== Snow Hare: sitting up still in the snow, only its tracks give it away
def snowhare_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=231, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); tl = R(f, 'tail', 0, default='petal_white'); ei = R(f, 'ear_in', 0, default='cloth_pink')
    tips = R(f, 'tips', 0, default=f.get('dark')) if (f.get('tips') or f.get('dark')) else None
    pt.add(limb([(70, 72), (69, 84), (70, 93)], [5, 3.8, 3.6]), body, bias=-0.16)                                    # far foreleg
    pt.add(ell(72, 94, 3.6, 2.2), body, bias=-0.16, cast=False)
    pt.add(ell(37, 80, 6, 5.4), tl, thick=3, fur=0.3)
    pt.add(blob([(40, 92), (38, 76), (44, 63), (56, 55), (70, 56), (78, 66), (79, 80), (74, 92), (56, 96)]), body, thick=14, fur=0.16, flow=270,
           marks=[(blob([(64, 64), (78, 66), (79, 82), (74, 92), (64, 88)]), bel, 0.25, 0.08)])
    pt.add(ell(52, 80, 14, 13, -10), body, thick=9, fur=0.12, flow=250, seam='all')                                   # the big haunch
    pt.add(blob([(36, 94), (44, 91), (60, 92), (68, 95), (60, 98), (40, 98)]), body, thick=3.5, fur=0.1, seam='all')  # the long hind foot flat on the snow
    pt.add(limb([(75, 70), (77, 83), (78, 93)], [6, 4.2, 3.8]), body, seam='all')                                      # near foreleg
    pt.add(ell(80, 94.5, 3.8, 2.3), body, cast=False)
    pt.add(blob([(62, 50), (66, 40), (76, 36), (86, 40), (90, 48), (86, 56), (74, 58), (66, 56)]), body, thick=7,
           marks=[(blob([(80, 48), (91, 48), (86, 57), (78, 57)]), bel, 0.0, 0.06)])
    for (base, tip, dl) in [((68, 40), (60, 14), -0.1), ((74, 38), (74, 12), 0.0)]:                                     # tall ears, black tips
        pt.add(limb([base, ((base[0] + tip[0]) / 2, (base[1] + tip[1]) / 2), tip], [6, 6.5, 3]), body, thick=2.4, cast=False, bias=dl,
               marks=[(limb([base, tip], [2.4, 1.2]), ei, 0.0)] + ([(ell(tip[0], tip[1] + 2, 4, 4), tips, 0.0)] if tips else []))
    img = pt.render(); px = Px(img)
    eye_px(px, 79, 42, f, big=True, default=('cloth_brown', 0))
    px.stamp(89, 48, ['nn'], {'n': C(*f.get('nose', ('cloth_pink', 2)))})
    for (a, b) in [((86, 51), (94, 50)), ((86, 52), (94, 54))]: px.line([a, b], PAL.darker(bel[2], 2))
    extras(px, f, spine=[(50, 60), (58, 55)], head=(72, 36), hscale=0.7)
    place()
    return px.img()


def tracks_fg(s, f, mood):
    g = ground_ramp('tundra', mood)
    for i, (x, y) in enumerate([(34, 104), (22, 110), (10, 116), (110, 102), (122, 108)]):
        for dx in (-2, 2):
            s.fill((((s.xx - x - dx) / 1.6) ** 2 + ((s.yy - y - (i % 2)) / 1.0) ** 2) <= 1, g[1])
    snowdrift_fg(s, f, mood)


def snow_hare(fi, f):
    return card(f, 'tundra', snowhare_draw, (80, 43), glow=(64, 60, 40), horizon_y=62, shadow=(62, 98, 26, 3), fg=tracks_fg,
                avoid=lambda x, y: 66 < x < 94 and 30 < y < 56)


# ===================================================================== Frost Lynx: the ice pounce, off the frozen falls
def lynx_draw(f, rim):
    place(rot=10, cx=64, cy=50, k=1.0, dx=0, dy=2)
    pt = Painter(rim_col=rim, seed=233, back=(0.75, -0.55, -0.3))
    fur = R(f, 'body', main=True, shift=-1); bel = R(f, 'belly'); dk = R(f, 'dark', 0); sp = R(f, 'spots', -1) if f.get('spots') else None
    st = R(f, 'stripes', 0) if f.get('stripes') else None
    pat = sp or st
    pt.add(limb([(82, 50), (90, 60), (100, 67), (106, 70)], [13, 9, 6.5, 6.5]), fur, bias=-0.15)
    pt.add(ell(109, 71, 6, 4, 20), fur, bias=-0.15, cast=False)
    pt.add(limb([(48, 44), (40, 55), (28, 59), (18, 58)], [16, 10, 7, 6.5]), fur, bias=-0.15)
    pt.add(ell(15, 58, 5.4, 3.8), fur, bias=-0.15, cast=False)
    pt.add(limb([(34, 40), (28, 36), (25, 33)], [8, 7.5, 7]), fur, thick=3, marks=[(ell(24, 32, 4.4, 4.4), dk, 0.0)])     # bobtail, black tip
    bm = [(blob([(90, 48), (88, 60), (76, 64), (60, 58), (70, 54), (84, 52)]), bel, 0.3, 0.1)]
    if pat: bm += [(ell(x, y, 2.4, 1.8), pat, 0.0) for (x, y) in [(44, 38), (54, 34), (64, 34), (74, 38), (50, 44), (62, 42), (72, 46), (84, 44)]]
    pt.add(blob([(32, 42), (40, 31), (56, 27), (72, 29), (86, 34), (95, 45), (93, 58), (80, 64), (62, 60), (46, 55), (36, 51)]), fur, thick=12,
           fur=0.14, flow=190, marks=bm)
    pt.add(blob([(34, 34), (48, 34), (56, 46), (48, 56), (34, 52)]), fur, thick=9, fur=0.1)                          # the haunch
    pt.add(limb([(44, 50), (35, 60), (23, 64), (13, 63)], [13, 9, 7, 6.5]), fur, seam='all')
    pt.add(ell(10, 63, 6, 4.2), fur, cast=False)
    pt.add(limb([(84, 48), (95, 57), (106, 62), (113, 62)], [14, 9, 7, 6.5]), fur)
    pt.add(ell(116, 62.5, 6.4, 4.4, 10), fur, cast=False)                                                              # the big snowshoe paw
    # head: a broad cat's skull, a short muzzle with a pale chin, the hanging cheek ruff and tall tufted ears
    for (base, tip, dl) in [((89, 31), (84, 13), -0.14)]:
        pt.add(tri((base[0] - 4, base[1] + 1), (base[0] + 4, base[1]), tip), fur, bulge=0.6, cast=False, bias=dl,
               marks=[(tri((base[0] - 1.5, base[1] - 3), (base[0] + 2, base[1] - 3), (tip[0], tip[1] + 4)), dk, 0.0)])
    pt.add(blob([(86, 46), (88, 54), (91, 59), (94, 54), (97, 60), (100, 54), (103, 57), (105, 51)]), fur, thick=2.4, fur=0.3, flow=90, cast=False)  # cheek ruff
    pt.add(blob([(84, 34), (92, 29), (102, 30), (108, 35), (110, 41), (106, 50), (96, 53), (87, 48)]), fur, thick=8, fur=0.06, flow=20)
    pt.add(blob([(102, 40), (108, 39), (114, 42), (114, 47), (108, 50), (102, 48)]), bel, thick=4)                     # muzzle
    for (base, tip, dl) in [((98, 30), (101, 11), 0.0)]:
        pt.add(tri((base[0] - 4, base[1] + 1), (base[0] + 4, base[1] + 1), tip), fur, bulge=0.6, cast=False, bias=dl,
               marks=[(tri((base[0] - 1.5, base[1] - 3), (base[0] + 2, base[1] - 3), (tip[0], tip[1] + 4)), dk, 0.0)])
    img = pt.render(); px = Px(img)
    for (x, y) in [(84, 13), (101, 11)]: px.line([(x, y), (x - 0.5, y - 5)], dk[0])                                   # ear tufts
    px.stamp(100, 36, ['kkk.', 'kywk', '.kk.'], {'k': INK, 'y': C(*f['eye']) if f['eye'][0] != 'ink' else C('petal_yellow', 2), 'w': WHITE})
    px.line([(99, 35), (103, 34)], dk[0])
    nose = C(*f['nose']) if f.get('nose') else C('cloth_pink', 2)
    px.stamp(112, 41, ['nn', '.n'], {'n': nose}); px.line([(113, 43), (113, 45), (110, 46)], INK)                     # nose and mouth
    for (x, y) in [(108, 44), (108, 46)]: px.line([(x, y), (x + 8, y - 0.5)], C('snow', 7))                            # whiskers
    extras(px, f, spine=[(50, 30), (60, 28), (70, 29), (80, 33)], head=(94, 30), hscale=0.8)
    place()
    return px.img()


def falls_bg(s, f, mood):
    pt = Painter(seed=234, key=(-0.4, -0.8, 0.45))
    rk = ramp('slate', None); ic = ramp('ice', None)
    pt.add(poly([(-10, 40), (34, 40), (40, 46), (38, 140), (-10, 140)]), rk, thick=10, flat=0.5)
    pt.add(poly([(-10, 36), (36, 36), (40, 42), (-10, 44)]), ramp('snow', None), thick=2, flat=0.5)
    s.over(pt.render())
    for x in range(108, 132):                                                                                         # a frozen waterfall
        s.fill((np.abs(s.xx - x) < 0.6) & (s.yy > -22) & (s.yy < 70), ic[2 + (x % 3)])


def frost_lynx(fi, f):
    return card(f, 'tundra', lynx_draw, (100, 44), glow=(64, 50, 44), horizon_y=66, bg=falls_bg, fg=lambda s, f_, m: (falling_snow(s, m), snowdrift_fg(s, f_, m)),
                avoid=lambda x, y: 88 < x < 116 and 30 < y < 56)


# ===================================================================== Tusk Seal: rearing up on the floe, bellowing
def walrus_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=235, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); mz = R(f, 'muzzle'); tk = R(f, 'tusk', 0)
    pt.add(blob([(10, 86), (20, 82), (28, 88), (20, 92), (6, 92)]), body, thick=2.4, bias=-0.1)
    pt.add(blob([(14, 88), (24, 74), (42, 62), (60, 48), (76, 40), (90, 42), (96, 56), (92, 76), (76, 92), (44, 96), (20, 94)]), body, thick=18,
           marks=[(blob([(50, 70), (70, 56), (90, 58), (90, 80), (70, 94), (50, 92)]), bel, 0.3, 0.08)] +
                 [(limb([(x, 50), (x - 4, 60)], [1.2, 1.2]), PAL_STEP(body), 0.0) for x in (54, 62, 70)])
    pt.add(blob([(70, 64), (82, 60), (94, 70), (98, 84), (90, 88), (78, 78)]), body, thick=4)                       # front flipper
    pt.add(blob([(76, 30), (84, 20), (96, 18), (106, 22), (110, 32), (106, 42), (92, 46), (80, 42)]), body, thick=9)    # head thrown up
    pt.add(blob([(92, 32), (104, 30), (112, 36), (110, 44), (100, 46), (92, 42)]), mz, thick=5, fur=0.15)             # whiskered muzzle
    img = pt.render(); px = Px(img)
    horns(px, tk, (96, 44), (92, 64), w=3.6, back=((104, 44), (104, 62)))                                           # long tusks
    eye_px(px, 90, 26, f, default=('cloth_brown', 0))
    px.stamp(100, 38, ['mmmm', '.mm.'], {'m': C('berry', 0)})
    for (x, y) in [(96, 34), (100, 33), (104, 35), (98, 37), (106, 38)]: px.dot(x, y, PAL.darker(mz[1], 1))
    extras(px, f, spine=[(50, 56), (62, 48), (74, 42)], head=(90, 18))
    place()
    return px.img()


def floe_bg(s, f, mood):
    w = ramp('water', None)
    if mood in ('night', 'dusk'): w = [PAL.darker(c, 1) for c in w]
    s.fill(s.yy >= 76, w[3]); s.fill((s.yy >= 76) & (np.sin(s.xx * 0.4 + s.yy) > 0.85), w[-1])
    pt = Painter(seed=236, key=(-0.4, -0.8, 0.45))
    pt.add(poly([(-4, 90), (10, 80), (110, 78), (130, 84), (124, 98), (0, 100)]), ramp('ice', None), thick=4, flat=0.5,
           marks=[(poly([(-4, 90), (130, 86), (130, 100), (-4, 100)]), [PAL.darker(c, 1) for c in ramp('ice', None)], 0.0)])
    s.over(pt.render())


def tusk_seal(fi, f):
    return card(f, 'tundra', walrus_draw, (90, 27), glow=(64, 54, 46), horizon_y=60, bg=floe_bg, avoid=lambda x, y: 82 < x < 114 and 16 < y < 48)


# ===================================================================== Ice Golem: the shard burst
def icegolem_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=237, key=(-0.4, -0.8, 0.45))
    st = R(f, 'body', main=True); acc = R(f, 'acc', 0, default='foam'); cr = R(f, 'crest', 0, default='foam')
    golem_core(pt, st, [PAL.darker(c, 1) for c in st])
    img = pt.render(); px = Px(img)
    spikes(px, cr, [(30, 28), (36, 26), (92, 26), (98, 28), (58, 14), (64, 12), (70, 14)], h=9, w=3.6, lean=0)
    ey = C(*f['eye']) if f.get('eye') else C('light_cool', 2)
    px.stamp(58, 22, ['eeeeeeeeee', 'eeehhhheee'], {'e': PAL.darker(ey, 1), 'h': WHITE})
    q = Painter(seed=238)                                                                                              # shards flying out of the slam
    for (x, y, r, a) in [(118, 70, 3, 20), (124, 84, 2.4, -30), (96, 66, 2, 60), (110, 60, 1.8, 0), (126, 64, 1.6, 40)]:
        q.add(poly([(x + r * math.cos(math.radians(a + d)), y + r * 1.6 * math.sin(math.radians(a + d))) for d in (0, 120, 240)]), acc, thick=1, seam=False)
    paste_over(px, q.render())
    place()
    return px.img()


def ice_golem(fi, f):
    from art93_c_dry import quake_fg
    return card(f, 'tundra', icegolem_draw, (63, 23), glow=(64, 50, 50), horizon_y=62,
                fg=lambda s, f_, m: (quake_fg(s, f_, m), falling_snow(s, m, 30)), avoid=lambda x, y: 52 < x < 76 and 14 < y < 30)


# ===================================================================== Woolly Yak: trampling on through the blizzard
def yak_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=239, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); sk = R(f, 'skirt', -1, default=f['body']); fc = R(f, 'face'); mz = R(f, 'muzzle')
    hf = R(f, 'hoof', 0); hr = R(f, 'horn', 0); tf = R(f, 'tuft', 0, default=f.get('belly'))
    pt.add(limb([(36, 74), (32, 86), (30, 95)], [10, 7, 6]), body, bias=-0.16); pt.add(ell(30, 96, 4, 2), hf, cast=False, bias=-0.1)
    pt.add(limb([(84, 74), (88, 86), (90, 95)], [10, 7, 6]), body, bias=-0.16); pt.add(ell(90.5, 96, 4, 2), hf, cast=False, bias=-0.1)
    pt.add(limb([(18, 56), (10, 62), (8, 74)], [5, 5, 7]), tf, fur=0.3, flow=100)                                     # shaggy tail
    pt.add(blob([(14, 70), (18, 52), (34, 42), (54, 38), (68, 28), (84, 26), (98, 36), (100, 54), (96, 70), (80, 76), (40, 76)]), body, thick=18,
           fur=0.2, flow=110)
    skirt = [(16, 62)]
    for i in range(12):                                                                                              # the long ragged fringe of its coat
        x = 18 + i * 7; skirt += [(x + 2, 80 + (i % 3) * 2), (x + 5, 76)]
    skirt += [(100, 62), (60, 70)]
    pt.add(poly(skirt), body, fur=0.25, flow=95, thick=6, seam=False, cast=False, bias=-0.04)
    pt.add(limb([(44, 82), (42, 90), (40, 96)], [9, 7, 6]), body, seam='all'); pt.add(ell(40, 97, 4.4, 2.2), hf, cast=False)
    pt.add(limb([(90, 82), (96, 90), (100, 96)], [9, 7, 6]), body, seam='all'); pt.add(ell(100.5, 97, 4.4, 2.2), hf, cast=False)
    pt.add(blob([(92, 40), (104, 38), (114, 46), (118, 58), (114, 66), (104, 66), (94, 56)]), fc, thick=8, fur=0.2, flow=80,
           marks=[(blob([(108, 56), (119, 58), (116, 67), (106, 67)]), mz, 0.0, 0.06)])
    pt.add(blob([(94, 34), (104, 30), (110, 36), (104, 42), (96, 42)]), tf, thick=3, fur=0.3, flow=270, cast=False)    # forelock
    img = pt.render(); px = Px(img)
    horns(px, hr, (100, 38), (92, 26), w=3.6, back=((108, 36), (116, 26)))
    eye_px(px, 106, 48, f, default=('cloth_brown', 0))
    px.stamp(115, 61, ['kk', 'k.'], {'k': INK})
    for (x, y) in [(116, 66), (112, 68)]: px.dot(x, y, C('snow', 7))                                                 # breath
    extras(px, f, spine=[(44, 40), (56, 36), (68, 28), (80, 26)], head=None)
    place()
    return px.img()


def woolly_yak(fi, f):
    from art93_c_c import blizzard_fg
    return card(f, 'tundra', yak_draw, (106, 48), glow=(64, 54, 46), horizon_y=62, shadow=(64, 98, 44, 4),
                fg=lambda s, f_, m: (blizzard_fg(s, f_, m), snowdrift_fg(s, f_, m)), avoid=lambda x, y: 96 < x < 120 and 40 < y < 60)


# ===================================================================== Rime Wisp: riding the wind, frost trailing behind
def wisp_draw(f, rim, cx=70, cy=44, flame=False):
    place(rot=0, cx=64, cy=50, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=241, key=(-0.4, -0.8, 0.45), amb=0.25)
    body = R(f, 'body', main=True); bel = R(f, 'belly', -1, default=f['body']); cl = R(f, 'cloud', -1, default=f.get('belly', f['body'])); fn = R(f, 'fin', -1, default=f.get('belly', f['body']))
    tail = limb([(cx - 8, cy + 4), (cx - 26, cy + 10), (cx - 44, cy + 4), (cx - 58, cy - 8)], [20, 14, 8, 2], n=10)
    pt.add(tail, cl, thick=5, fur=0.15, flow=170, seam=False)
    pt.add(ell(cx, cy, 18, 16), body, thick=11, marks=[(ell(cx + 3, cy + 6, 12, 8), bel, 0.0, 0.06)])
    pt.add(tri((cx - 4, cy - 14), (cx + 6, cy - 15), (cx + 4, cy - 26)), fn, bulge=0.6, cast=False)                  # a little crest-fin
    img = pt.render(); px = Px(img)
    ey = C(*f['eye']) if f.get('eye') and f['eye'][0] != 'ink' else INK
    px.stamp(cx + 2, cy - 4, ['ee', 'eh'], {'e': ey, 'h': WHITE}); px.stamp(cx + 10, cy - 4, ['ee', 'he'], {'e': ey, 'h': WHITE})
    px.line([(cx + 5, cy + 3), (cx + 7, cy + 4), (cx + 9, cy + 3)], ey)
    px.stamp(cx - 10, cy - 10, ['.ww', 'ww.'], {'w': WHITE})
    for (x, y) in [(cx - 40, cy - 14), (cx - 52, cy - 2), (cx - 30, cy + 18), (cx + 24, cy - 16), (cx + 22, cy + 14)]:
        px.stamp(x - 1, y - 1, ['.w.', 'www', '.w.'], {'w': C('snow', 7)})
    extras(px, f, spine=None, head=(cx + 2, cy - 14), hscale=0.8)
    place()
    return px.img()


def rime_wisp(fi, f):
    from art93_c_steppe import wind_lines
    return card(f, 'tundra', wisp_draw, (76, 42), glow=(66, 44, 40), horizon_y=66, fg=lambda s, f_, m: (wind_lines(s, m, 10), snowdrift_fg(s, f_, m)),
                avoid=lambda x, y: 60 < x < 90 and 30 < y < 54)


# ===================================================================== Snowcap Penguin: sliding downhill on its belly
def penguin_draw(f, rim):
    place(rot=14, cx=64, cy=62, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=243, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); acc = R(f, 'acc', 0, default='cloth_orange')
    pt.add(blob([(26, 62), (18, 58), (14, 64), (22, 68)]), acc, thick=1.6, bias=-0.1)                                 # feet trailing
    pt.add(blob([(24, 66), (32, 54), (52, 48), (76, 48), (94, 54), (100, 64), (90, 72), (60, 74), (34, 72)]), body, thick=11,
           marks=[(blob([(34, 70), (60, 66), (92, 64), (90, 74), (60, 76), (34, 74)]), bel, 0.0, 0.12)])
    pt.add(blob([(66, 56), (52, 58), (36, 62), (34, 65), (50, 64), (64, 62)]), body, thick=2.4, bias=-0.06)          # flipper held back along its side
    pt.add(ell(102, 58, 9, 8), body, thick=6, marks=[(ell(106, 62, 6, 4), bel, 0.0, 0.1)])
    pt.add(blob([(109, 56), (118, 57), (118, 60), (110, 61)]), acc, thick=1.6)
    img = pt.render(); px = Px(img)
    eye_px(px, 104, 54, f, default=('salt', 4))
    px.line([(100, 52), (106, 51)], WHITE)
    extras(px, f, spine=[(50, 48), (64, 47), (78, 48)], head=(100, 50), hscale=0.7)
    place()
    return px.img()


def slope_fg(s, f, mood):
    g = ground_ramp('tundra', mood)
    rng = np.random.RandomState(6)
    for i in range(36):
        x = rng.normal(26, 14); y = rng.normal(66, 8)
        s.fill((np.abs(s.xx - x) < 0.9) & (np.abs(s.yy - y) < 0.9), C('snow', 7) if i % 2 else g[-1])
    snowdrift_fg(s, f, mood)


def snowcap_penguin(fi, f):
    def bg(s, f_, m):
        g = ground_ramp('tundra', m)
        s.fill(s.yy >= 50 + (s.xx - 0) * 0.26, g[3])
        s.fill(np.abs(s.yy - 50 - s.xx * 0.26) < 0.8, g[-1])
    return card(f, 'tundra', penguin_draw, (106, 68), glow=(64, 60, 40), horizon_y=56, bg=bg, fg=slope_fg,
                avoid=lambda x, y: 96 < x < 124 and 58 < y < 80)


# ===================================================================== Winter Elk: antlers hung with ice, breath steaming
def elk_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=-4, dy=4)
    pt = Painter(rim_col=rim, seed=245)
    body = R(f, 'body', main=True); bel = R(f, 'belly'); hf = R(f, 'hoof', 0); fc = R(f, 'face'); ant = ramp(f.get('antler', 'marble'), None)
    mn = R(f, 'mane', -1, default=f.get('face'))
    ex, ey = stag_core(pt, f, body, bel, hf, fc, ant)
    pt.add(blob([(74, 42), (86, 36), (94, 44), (90, 58), (80, 58)]), mn, fur=0.3, flow=270, thick=4, seam=False, cast=False)
    img = pt.render(); px = Px(img)
    antlers(px, ant, (92, 20), 1.35, tips=5)
    tip = ramp(f.get('antler_tip', 'ice'), None)
    for (x, y) in [(80, 2), (96, -2), (104, 6), (72, 8), (88, 4)]:
        px.line([(x, y), (x, y + 4)], tip[-1]); px.dot(x, y + 5, tip[2])                                             # icicles
    eye_px(px, ex, ey + 1, f, big=True, default=('cloth_brown', 1))
    px.stamp(105, 30, ['kk'], {'k': INK})
    for (x, y) in [(110, 30), (114, 28), (118, 30), (113, 33)]: px.dot(x, y, C('snow', 7))
    extras(px, f, spine=[(44, 44), (54, 43), (64, 43)], head=None)
    place()
    return px.img()


def winter_elk(fi, f):
    return card(f, 'tundra', elk_draw, (92, 30), glow=(60, 50, 42), horizon_y=62, shadow=(56, 99, 34, 3),
                fg=lambda s, f_, m: (falling_snow(s, m, 30), snowdrift_fg(s, f_, m)), avoid=lambda x, y: 80 < x < 108 and 18 < y < 40)


CARDS = {'snow_hare': snow_hare, 'frost_lynx': frost_lynx, 'tusk_seal': tusk_seal, 'ice_golem': ice_golem, 'woolly_yak': woolly_yak,
         'rime_wisp': rime_wisp, 'snowcap_penguin': snowcap_penguin, 'winter_elk': winter_elk}
