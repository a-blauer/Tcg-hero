# 0.92.2 new card pictures: the bosses (The Broodmother, The Slime King, The Iron Warden, The Deep Wyrm, The Pale Scholar, The Hollow Stag,
# The Buried Colossus, The Cinder Tyrant, The Prism Sovereign, The Tide Mother, The Harvest Warden, The Elder Morel, The Hollow King).
import math
import numpy as np
from art93_kit import *          # noqa: F401,F403
from art93_scenes import *       # noqa: F401,F403
from art93_c_a import eye_px, INK, WHITE, PAL_STEP
from art93_c_b import stalag_fg, crystal_fg
from art93_c_meadow import slime_core, stag_core, antlers, flowers_fg
from art93_c_dry import golem_core, quake_fg
from art93_c_fire import flame_jet, embers_up
from art93_c_coast import water_band, splash
from art93_c_ruin import library_bg, vault_bg
from art93_c_wood import leaves_fg
from art93_c_deep import rainbow
from art93_c_fungal import morel_draw, caps_fg
from art93_c_c import storm_clouds


def webs_bg(s, f, mood):
    silk = C('cloth_white', 2) if mood not in ('night', 'dusk') else C('light_cool', 1)
    for (cx, cy, R_) in [(10, -10, 40), (124, -6, 36)]:
        for a in range(0, 360, 30):
            r = math.radians(a)
            for t in np.linspace(0, R_, 80): s.fill((np.abs(s.xx - cx - t * math.cos(r)) < 0.5) & (np.abs(s.yy - cy - t * math.sin(r)) < 0.5), silk)
        for rr in (10, 20, 30):
            for t in np.linspace(0, 2 * math.pi, 160): s.fill((np.abs(s.xx - cx - rr * math.cos(t)) < 0.5) & (np.abs(s.yy - cy - rr * math.sin(t)) < 0.5), silk)


# ===================================================================== The Broodmother: looming over her egg sacs, every eye on us
def brood_draw(f, rim):
    place(rot=0, cx=64, cy=56, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=401, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); lg = R(f, 'leg', -1, default=f['body']); mk = R(f, 'mark', 0); eg = R(f, 'egg', 0, default='fur_cream')
    sp = R(f, 'spike', 0, default=f.get('mark')); fg_ = R(f, 'fang', 0, default='salt')
    for (x, y) in [(14, 26), (118, 22), (24, 44)]:                                                                    # egg sacs on threads
        pt.add(ell(x, y, 5, 6), eg, thick=3, seam=False)
    pt.add(blob([(36, 34), (44, 14), (64, 6), (84, 14), (92, 34), (84, 50), (64, 56), (44, 50)]), body, thick=18,
           marks=[(blob([(54, 16), (64, 12), (74, 16), (72, 30), (64, 36), (56, 30)]), mk, 0.0), (ell(64, 44, 5, 4), mk, 0.0)])     # abdomen
    for side in (-1, 1):
        for i in range(4):
            a = (64 + side * 8, 58 + i * 2); k = (64 + side * (30 + i * 6), 30 + i * 12); e = (64 + side * (46 + i * 4), 70 + i * 10)
            pt.add(limb([a, k, e], [7, 6, 3]), lg, thick=2.6, seam='all', bias=-0.12 if i % 2 else 0)
    pt.add(blob([(50, 60), (54, 50), (64, 46), (74, 50), (78, 60), (74, 72), (64, 76), (54, 72)]), body, thick=10)
    img = pt.render(); px = Px(img)
    ey = C(*f['eye']) if f.get('eye') else C('magic_red', 3)
    for (x, y) in [(58, 56), (62, 54), (66, 54), (70, 56), (56, 60), (60, 59), (68, 59), (72, 60)]:
        px.stamp(x - 0.5, y, ['ee', 'eh'], {'e': ey, 'h': WHITE})
    px.stamp(57, 68, ['ff....ff', 'ff....ff', '.f....f.', '.f....f.'], {'f': fg_[-1]})
    spikes(px, sp, [(50, 18), (58, 10), (70, 10), (78, 18)], h=7, w=3, lean=0)
    for (x, y) in [(14, 20), (118, 16), (24, 38)]: px.line([(x, y), (x, -22)], C('cloth_white', 3))
    place()
    return px.img()


def boss_broodmother(fi, f):
    return card(f, 'cave', brood_draw, (64, 56), glow=(64, 46, 52), horizon_y=74, bg=webs_bg, fg=stalag_fg, avoid=lambda x, y: 50 < x < 78 and 48 < y < 74)


# ===================================================================== The Slime King: enthroned on its own flood, crown askew
def king_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=403, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); core = R(f, 'core', -1); cr = R(f, 'crown', -1, default='gold'); jw = R(f, 'jewel', 0, default='cloth_red')
    slime_core(pt, None, body, core, cx=64, cy=72, w=46, h=40, squash=0.15)
    for (x, y, r) in [(16, 94, 7), (110, 96, 8), (124, 88, 5)]:
        slime_core(pt, None, body, core, cx=x, cy=y, w=r, h=r * 0.9)
    pt.add(poly([(46, 40), (48, 28), (54, 34), (60, 22), (66, 32), (72, 20), (78, 32), (84, 26), (86, 40), (66, 42)]), cr, thick=3, flat=0.4,
           marks=[(poly([(40, 36), (90, 36), (90, 41), (40, 41)]), [PAL.darker(c, 1) for c in cr], 0.0)])
    img = pt.render(); px = Px(img)
    for (x, y) in [(54, 38), (66, 38), (78, 38)]: px.stamp(x - 1, y - 1, ['jj', 'jh'], {'j': jw[2], 'h': jw[-1]})
    for (x, y) in [(48, 28), (60, 22), (72, 20), (84, 26)]: px.dot(x, y, cr[-1])
    sh = R(f, 'shine', 0, default='foam')
    px.stamp(28, 48, ['.www', 'www.', 'ww..'], {'w': sh[-1]})
    px.line([(48, 60), (56, 58)], INK); px.line([(72, 58), (80, 60)], INK)                                           # heavy-lidded, smug
    px.stamp(50, 61, ['kkk', 'kwk'], {'k': INK, 'w': WHITE}); px.stamp(74, 61, ['kkk', 'kwk'], {'k': INK, 'w': WHITE})
    px.line([(56, 74), (62, 76), (68, 76), (74, 73)], INK)
    for (x, y) in [(14, 92), (108, 94), (122, 87)]: px.stamp(x, y, ['k.k'], {'k': INK})
    place()
    return px.img()


def throne_bg(s, f, mood):
    red = ramp('cloth_red', None); gd = ramp('gold', None); st = ramp('stone', None)
    s.fill(s.yy < 80, st[1])
    for x in range(-4, 140, 12):
        for y in range(-22, 80, 8):
            s.fill((np.abs(s.xx - x - 6 - (y // 8 % 2) * 6) < 5.4) & (np.abs(s.yy - y - 4) < 3.4), st[2] if (x + y) % 3 else st[1])
    s.fill((np.abs(s.xx - 64) < 30) & (s.yy > -22) & (s.yy < 80), red[1]); s.fill((np.abs(s.xx - 64) < 28) & (s.yy > -22) & (s.yy < 80), red[2])
    s.fill((np.abs(s.xx - 64) < 30) & (np.abs(s.yy + 4) < 1.2), gd[3])
    for x in (12, 116):
        s.glow(x, 30, [10, 6], [C('fire', 1), C('fire', 3)]); s.fill((np.abs(s.xx - x) < 1.4) & (s.yy > 34) & (s.yy < 46), C('iron', 2))


def boss_king_slime(fi, f):
    return card(f, 'ruin', king_draw, (64, 62), glow=None, horizon_y=80, bg=throne_bg, avoid=lambda x, y: 40 < x < 90 and 6 < y < 80)


# ===================================================================== The Iron Warden: breaking out through its own gate
def warden_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.08, dx=0, dy=2)
    pt = Painter(rim_col=rim, seed=405, key=(-0.4, -0.8, 0.45))
    st = R(f, 'body', main=True); gl = R(f, 'glow', 0, default='magic_blue'); rs = R(f, 'rust', 0, default='rust'); hr = R(f, 'horn', -1, default='steel')
    golem_core(pt, st, [PAL.darker(c, 1) for c in st])
    img = pt.render(); px = Px(img)
    q = Painter(seed=406, outline=False, amb=0.7); q.add(poly([(56, 40), (72, 40), (72, 58), (56, 58)]), gl, thick=3, seam=False, cast=False); paste_over(px, q.render())
    for x in range(57, 72, 3): px.line([(x, 40), (x, 58)], INK)                                                       # the grate over its core
    for pts in ([(40, 46), (42, 54), (40, 62)], [(86, 48), (84, 58)], [(52, 70), (54, 80)], [(28, 54), (30, 66)]): px.line(pts, rs[2])   # rust runs
    horns(px, hr, (60, 14), (56, 2), w=3.6); horns(px, hr, (68, 14), (72, 2), w=3.6)
    px.stamp(58, 22, ['eeeeeeeeee', 'eehhhhhhee'], {'e': gl[2], 'h': gl[-1]})
    place()
    return px.img()


def gate_bg(s, f, mood):
    vault_bg(s, f, mood)
    ir = ramp('iron', None)
    for x in range(14, 124, 9): s.fill((np.abs(s.xx - x) < 1.6) & (s.yy > -22) & (s.yy < 84), ir[1])
    for y in (0, 30, 60): s.fill((np.abs(s.yy - y) < 1.4) & (s.xx > 10) & (s.xx < 126), ir[1])
    q = Painter(seed=407)
    for (x, y, a) in [(110, 70, 30), (20, 74, -40), (118, 56, 70)]:
        q.add(limb([(x - 6 * math.cos(math.radians(a)), y - 6 * math.sin(math.radians(a))), (x + 6 * math.cos(math.radians(a)), y + 6 * math.sin(math.radians(a)))], [2.6, 2.6]), ir, thick=1, seam=False)
    s.over(q.render())


def boss_iron_warden(fi, f):
    return card(f, 'ruin', warden_draw, (63, 22), glow=(64, 50, 52), horizon_y=84, bg=gate_bg, fg=lambda s, f_, m: quake_fg(s, f_, m),
                avoid=lambda x, y: 52 < x < 76 and 12 < y < 30)


# ===================================================================== The Deep Wyrm: rising from the magma, breathing it
def wyrm_draw(f, rim):
    place(rot=0, cx=64, cy=56, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=409, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly'); sp = R(f, 'spike', 0, default='fire'); hr = R(f, 'horn', -1, default='fur_cream')
    fn = R(f, 'fin', -1, default=f.get('spike')); mw = ramp(f.get('maw', 'fire'), None)
    neck = [(40, 104), (36, 80), (44, 58), (60, 42), (76, 32), (88, 28)]
    finm = None
    for i, (x, y) in enumerate(neck[1:5]):
        e = tri((x - 7, y + 2), (x + 4, y - 2), (x - 9 - i, y - 16)); finm = e if finm is None else finm | e
    pt.add(finm, fn, thick=2, seam=False, flat=0.4)
    pt.add(limb(neck, [22, 20, 18, 15, 13, 12], n=10), body, thick=8,
           marks=[(limb([(48, 104), (44, 80), (52, 60), (66, 46), (80, 36)], [8, 8, 7, 6, 5]), bel, 0.0, 0.08)] +
                 [(limb([(x - 8, y - 2), (x + 8, y + 2)], [1.6, 1.6]), PAL_STEP(bel), 0.0) for (x, y) in [(46, 86), (48, 72), (56, 58)]])
    pt.add(limb([(100, 104), (106, 86), (122, 80), (134, 90)], [14, 14, 13, 12], n=8), body, thick=6, bias=-0.06)
    pt.add(blob([(80, 24), (90, 14), (104, 12), (118, 18), (124, 26), (114, 30), (98, 30), (86, 32)]), body, thick=7)
    pt.add(blob([(88, 32), (102, 34), (116, 40), (106, 42), (90, 38)]), body, thick=3, bias=-0.06)
    img = pt.render(); px = Px(img)
    horns(px, hr, (92, 14), (78, 2), w=4.4, back=((98, 13), (88, -2)))
    eye_px(px, 102, 18, f, default=('petal_yellow', 4))
    px.stamp(100, 30, ['mmmmmmmmmmmmmm', '.mmmmmmmmmmmm.'], {'m': C('berry', 0)})
    for x in range(101, 117, 3): px.dot(x, 30, WHITE); px.dot(x + 1, 32, WHITE)
    flame_jet(px, [(116, 34), (126, 44), (138, 56)], mw, 3, 16)
    spikes(px, sp, [(42, 64), (48, 54), (58, 44), (70, 36)], h=6, w=3, lean=-0.4)
    place()
    return px.img()


def magma_pool(s, f, mood):
    lv = ramp(f.get('pool', 'lava'), None)
    s.fill(s.yy >= 88 + 1.4 * np.sin(s.xx * 0.2), lv[2])
    for y in (92, 98, 106): s.fill((np.abs(s.yy - y - np.sin(s.xx * 0.3 + y) * 0.8) < 0.6) & (np.sin(s.xx * 0.4 + y) > 0.2), lv[-1])
    for (x, y) in [(40, 90), (100, 90)]:
        s.fill((np.abs(((s.xx - x) / 16) ** 2 + ((s.yy - y) / 3) ** 2 - 1) < 0.3), lv[-1])
    embers_up(s, mood, 30)


def boss_wyrm(fi, f):
    return card(f, 'cave', wyrm_draw, (102, 19), glow=(70, 46, 52), horizon_y=74, fg=magma_pool, avoid=lambda x, y: 90 < x < 126 and 8 < y < 32)


# ===================================================================== The Pale Scholar: still lecturing, book open, frost on every page
def scholar_draw(f, rim):
    place(rot=0, cx=64, cy=56, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=411, key=(-0.4, -0.8, 0.45), amb=0.25)
    body = R(f, 'body', main=True); bel = R(f, 'belly', -1, default=f['body']); wg = R(f, 'wing', 0, default=f['body']); cp = R(f, 'cap', 0, default='cloth_navy')
    ts = R(f, 'tassel', 0, default='gold'); bk = R(f, 'book', 0, default='cloth_navy'); be = R(f, 'beak', 0, default='gold'); er = R(f, 'eye_ring', 0, default='magic_teal')
    pt.add(blob([(36, 30), (16, 34), (6, 50), (14, 58), (30, 52)]), wg, thick=4, bias=-0.1, fur=0.1)                  # far wing raised, lecturing
    gown = [(40, 40), (42, 24), (52, 16), (76, 16), (86, 24), (88, 40)]
    for k in range(6): gown += [(92 - k * 9, 96 + (k % 2) * 6), (88 - k * 9, 90)]
    gown += [(36, 96)]
    pt.add(poly(gown), body, thick=12, fur=0.08, flow=90, marks=[(blob([(52, 40), (76, 40), (74, 70), (54, 70)]), bel, 0.2, 0.08)])
    pt.add(blob([(76, 44), (98, 48), (100, 60), (78, 60)]), bk, thick=2, flat=0.5,
           marks=[(poly([(80, 46), (98, 49), (98, 51), (80, 48)]), ramp('ui_paper', None), 0.0)])                        # the open book
    pt.add(blob([(76, 42), (88, 46), (92, 56), (80, 58)]), wg, thick=3)
    pt.add(blob([(44, 26), (46, 10), (54, 4), (74, 4), (82, 10), (84, 26), (64, 30)]), body, thick=8)                  # head
    pt.add(poly([(40, 2), (64, -8), (88, 2), (64, 10)]), cp, thick=2, flat=0.5)                                         # mortarboard
    img = pt.render(); px = Px(img)
    px.line([(64, 2), (84, 6), (86, 16)], ts[2]); px.stamp(85, 16, ['tt', 'tt', 'tt'], {'t': ts[-1]})
    for side in (-1, 1):
        x = 64 + side * 8
        px.stamp(x - 4, 10, ['.rrrr.', 'rwwwwr', 'rwkkwr', 'rwkkwr', 'rwwwwr', '.rrrr.'], {'r': er[2], 'w': C('snow', 7), 'k': C(*f['eye']) if f.get('eye') else INK})
    px.stamp(62, 18, ['bb', 'bb', '.b'], {'b': be[2]})
    for (x, y) in [(84, 52), (88, 53), (92, 54)]: px.line([(x, y), (x + 3, y + 0.6)], INK)
    for (x, y) in [(102, 40), (106, 34), (98, 30), (110, 46)]: px.stamp(x - 1, y - 1, ['.w.', 'www', '.w.'], {'w': C('snow', 7)})
    extras(px, f, spine=None, head=None)
    place()
    return px.img()


def boss_lich_owl(fi, f):
    return card(f, 'ruin', scholar_draw, (64, 13), glow=(64, 40, 50), horizon_y=86, bg=library_bg, moods={'base': 'night'},
                avoid=lambda x, y: 50 < x < 80 and 2 < y < 24)


# ===================================================================== The Hollow Stag: leading the wild hunt, its hollow chest alight
def hstag_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=-4, dy=4)
    pt = Painter(rim_col=rim, seed=413)
    body = R(f, 'body', main=True); bel = R(f, 'belly', 0, default=f['body']); hf = R(f, 'hoof', 0, default='coal'); dk = R(f, 'dark', 0, default='coal')
    gl = ramp(f.get('glow', 'magic_green'), None); ms = R(f, 'moss', 0, default='leaf_dark')
    ex, ey = stag_core(pt, f, body, bel, hf, dk, None)
    pt.add(blob([(40, 46), (56, 42), (72, 44), (66, 50), (50, 50)]), ms, fur=0.3, thick=2, seam=False, cast=False)
    img = pt.render(); px = Px(img)
    q = Painter(seed=414, outline=False, amb=0.7); q.add(ell(62, 56, 10, 7), gl, thick=3, seam=False, cast=False); paste_over(px, q.render())
    for x in (55, 60, 65, 70): px.line([(x, 49), (x - 1, 63)], body[0])                                              # ribs over the hollow
    antlers(px, ramp(f.get('antler', 'bark'), None), (92, 20), 1.5, tips=5)
    lv = ramp(f.get('leaves', 'leaf'), None)
    for (x, y) in [(74, 2), (88, -6), (102, -4), (110, 8), (68, 12), (96, 6)]: px.stamp(x - 1, y - 1, ['.l.', 'lhl', '.l.'], {'l': lv[2], 'h': lv[-1]})
    ey_ = gl[-1]
    px.stamp(ex - 1, ey, ['gg', 'gh'], {'g': ey_, 'h': WHITE})
    for pts in ([(40, 60), (44, 66)], [(76, 58), (72, 64)]): px.line(pts, gl[3])                                      # glowing runes
    place()
    return px.img()


def hunt_bg(s, f, mood):
    gl = ramp(f.get('glow', 'magic_green'), None)
    for (x0, k) in [(20, 0.7), (112, 0.6)]:                                                                           # spirit stags of the wild hunt
        y0 = 64
        s.fill((((s.xx - x0) / (8 * k)) ** 2 + ((s.yy - y0 + 10 * k) / (4 * k)) ** 2) <= 1, gl[1])
        s.fill((np.abs(s.xx - x0 - 7 * k) < 1.6 * k) & (s.yy > y0 - 22 * k) & (s.yy < y0 - 10 * k), gl[1])
        s.fill((((s.xx - x0 - 9 * k) / (3 * k)) ** 2 + ((s.yy - y0 + 22 * k) / (2.2 * k)) ** 2) <= 1, gl[1])
        for lx in (-6, -2, 3, 6): s.fill((np.abs(s.xx - x0 - lx * k) < 0.8) & (s.yy > y0 - 8 * k) & (s.yy < y0 + 1), gl[1])
        for a in (-1, 1): s.fill((np.abs(s.xx - x0 - 9 * k - a * (y0 - 24 * k - s.yy) * 0.5) < 0.6) & (s.yy > y0 - 34 * k) & (s.yy < y0 - 24 * k), gl[2])


def boss_hollow_stag(fi, f):
    return card(f, 'forest', hstag_draw, (92, 28), glow=(60, 50, 50), horizon_y=66, shadow=(56, 99, 34, 3), bg=hunt_bg, fg=leaves_fg,
                moods={'base': 'dusk'}, avoid=lambda x, y: 80 < x < 108 and 18 < y < 40)


# ===================================================================== The Buried Colossus: the king's fist rising out of the sand
def colossus_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=415, key=(-0.4, -0.8, 0.45))
    st = R(f, 'stone', main=True); gd = R(f, 'gold', 0, default='gold'); jw = R(f, 'jewel', 0, default='water_teal'); sr = R(f, 'stripe', 0, default='water_teal')
    pt.add(blob([(4, 100), (8, 72), (30, 62), (98, 62), (122, 72), (128, 100)]), st, thick=14, flat=0.3,
           marks=[(blob([(44, 62), (84, 62), (80, 84), (48, 84)]), gd, 0.0)])                                           # shoulders and collar rising from the sand
    nemes = blob([(36, 66), (38, 34), (46, 14), (64, 6), (82, 14), (90, 34), (92, 66), (80, 70), (48, 70)])
    pt.add(nemes, gd, thick=12, flat=0.2, marks=[(poly([(30, y), (98, y), (98, y + 3), (30, y + 3)]), sr, 0.0) for y in range(14, 70, 7)])
    pt.add(blob([(48, 60), (48, 28), (56, 20), (72, 20), (80, 28), (80, 60), (64, 66)]), st, thick=9, flat=0.25)       # the face
    pt.add(poly([(58, 60), (70, 60), (68, 74), (60, 74)]), sr, thick=2, flat=0.4)                                       # beard
    pt.add(limb([(110, 104), (111, 74), (110, 52)], [18, 16, 15]), st, thick=6, flat=0.3, seam='all',
           marks=[(poly([(98, 56), (124, 56), (124, 60), (98, 60)]), gd, 0.0)])                                       # the forearm bursting up, a gold band at the wrist
    pt.add(blob([(97, 48), (98, 32), (104, 26), (118, 26), (124, 32), (124, 48), (116, 54), (102, 54)]), st, thick=8, flat=0.3)   # the back of the fist
    for i in range(4):                                                                                                  # four curled fingers facing us
        pt.add(blob([(99 + i * 6, 30), (104 + i * 6, 30), (105 + i * 6, 42), (102 + i * 6, 44), (99 + i * 6, 42)]), st, thick=3, flat=0.2, seam='all')
    pt.add(limb([(98, 46), (106, 47), (113, 44)], [6, 5.4, 4.6]), st, thick=3, flat=0.2, seam='all')                    # the thumb wrapped across
    img = pt.render(); px = Px(img)
    ey = C(*f.get('eye', ('magic_teal', 3)))
    px.stamp(54, 36, ['kkkkk..kkkkk', 'keeek..keeek'], {'k': INK, 'e': ey})
    px.line([(58, 52), (70, 52)], PAL.darker(st[1], 1))
    px.stamp(62, 6, ['.jj.', 'jhhj', '.jj.'], {'j': jw[2], 'h': jw[-1]})
    place()
    return px.img()


def sand_burst(s, f, mood):
    quake_fg(s, f, mood, 110, 98)
    g = ground_ramp('desert', mood)
    rng = np.random.RandomState(4)
    for i in range(40):
        x = rng.normal(110, 12); y = rng.uniform(30, 96)
        s.fill((np.abs(s.xx - x) < 0.6) & (np.abs(s.yy - y) < 0.6), g[-1] if i % 2 else g[2])


def boss_desert(fi, f):
    return card(f, 'desert', colossus_draw, (64, 37), glow=(64, 44, 52), horizon_y=62, fg=sand_burst, avoid=lambda x, y: 48 < x < 82 and 28 < y < 46)


# ===================================================================== The Cinder Tyrant: roaring, its molten maw open
def tyrant_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=417, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); bel = R(f, 'belly', 0, default='lava'); sp = R(f, 'spike', 0, default='obsidian'); cl = R(f, 'claw', 0, default='obsidian')
    ck = ramp(f.get('crack', 'fire'), None); mw = ramp(f.get('maw', 'fire'), None)
    pt.add(limb([(46, 70), (40, 84), (46, 96)], [16, 10, 8]), body, bias=-0.15)
    pt.add(limb([(40, 60), (22, 64), (8, 74), (0, 84)], [16, 12, 7, 3]), body, thick=5)                               # tail
    pt.add(blob([(34, 66), (38, 48), (54, 36), (72, 30), (86, 36), (90, 52), (82, 70), (60, 78), (42, 76)]), body, thick=15,
           marks=[(blob([(64, 56), (86, 50), (86, 66), (70, 76), (60, 70)]), bel, 0.2, 0.2)])
    pt.add(blob([(46, 60), (60, 58), (66, 72), (60, 84), (48, 80)]), body, thick=9)
    pt.add(limb([(56, 80), (58, 90), (64, 96)], [10, 8, 8]), body, seam='all')
    pt.add(limb([(80, 52), (88, 58), (92, 56)], [5, 4, 3]), body, seam='all')                                         # the small arm
    pt.add(limb([(78, 38), (88, 28), (96, 24)], [16, 14, 13]), body, seam=False, cast=False)
    pt.add(blob([(88, 26), (100, 34), (116, 36), (124, 40), (116, 46), (100, 44), (90, 38)]), body, thick=5)          # lower jaw dropped
    pt.add(blob([(88, 16), (98, 10), (114, 12), (126, 18), (128, 24), (114, 26), (98, 28), (88, 26)]), body, thick=7)
    img = pt.render(); px = Px(img)
    px.stamp(96, 26, ['mmmmmmmmmmmmmmmmmmmmmmmmmmm', '.mmmmmhhhhhhhhhhhmmmmmmmm..', '..mmmmmmmmmmmmmmmmmmmmmm...', '....mmmmmmmmmmmmmmmmmm.....',
                      '......mmmmmmmmmmmmmmm......'], {'m': mw[1], 'h': mw[-1]})
    for x in range(98, 126, 3): px.stamp(x, 25, ['w', 'w'], {'w': WHITE}); px.dot(x + 1, 34, WHITE)
    eye_px(px, 104, 15, f, default=('petal_yellow', 4))
    for pts in ([(44, 50), (50, 58), (46, 66)], [(66, 40), (62, 48)], [(76, 60), (72, 68)], [(20, 66), (28, 70)], [(100, 18), (110, 20)]):
        px.line(pts, ck[-1])
    spikes(px, sp, [(42, 46), (50, 40), (60, 34), (70, 30), (80, 30), (90, 22), (98, 12)], h=8, w=3.6, lean=-0.3)
    for (x, y) in [(92, 57), (94, 57)]: px.dot(x, y, cl[-1])
    place()
    return px.img()


def boss_volcanic(fi, f):
    from art93_c_b import lava_fg
    return card(f, 'volcanic', tyrant_draw, (104, 16), glow=(70, 50, 52), horizon_y=66, shadow=(54, 97, 34, 3.5),
                fg=lambda s, f_, m: (embers_up(s, m, 30), lava_fg(s, f_, m)), avoid=lambda x, y: 90 < x < 128 and 6 < y < 42)


# ===================================================================== The Prism Sovereign: staff raised, splitting the light
def sovereign_draw(f, rim):
    place(rot=0, cx=64, cy=100, k=0.86, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=419, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); sk = R(f, 'skin', 0, default='petal_violet'); b1 = R(f, 'band1', 0, default='crystal_pink'); b2 = R(f, 'band2', 0, default='magic_teal')
    co = R(f, 'collar', 0, default='crystal_pink'); cr = R(f, 'crown', 0, default='magic_gold'); stf = R(f, 'staff', 0, default='gold'); pr = R(f, 'prism', 0, default='magic_teal')
    hair = [PAL.darker(c, 1) for c in body]
    pt.add(blob([(54, 10), (58, 4), (70, 4), (74, 10), (76, 30), (70, 34), (58, 34), (52, 30)]), hair, thick=4, fur=0.2, flow=90, bias=-0.08)  # hair behind
    # the far arm held out low, palm open and glowing
    pt.add(limb([(52, 34), (44, 44), (40, 56)], [7, 5.4, 4.4]), sk, seam='all', bias=-0.1); pt.add(ell(39, 58.5, 3.4, 3.8), sk, bias=-0.1, cast=False)
    # the gown: a fitted bodice, a skirt of crystal facets
    gown = poly([(56, 50), (72, 50), (80, 62), (98, 100), (30, 100), (48, 62)])
    facets = [(poly([(64, 52), (64 + d * 3, 52), (64 + d * 34, 100), (64 + d * 22, 100)]), b1 if i % 2 else b2, 0.0) for i, d in enumerate((-1, 1))]
    facets += [(poly([(30, y), (100, y), (100, y + 2.4), (30, y + 2.4)]), b1 if (y // 12) % 2 else b2, 0.0) for y in (74, 86, 96)]
    pt.add(gown, body, thick=12, flat=0.3, marks=facets)
    pt.add(blob([(52, 30), (58, 27), (70, 27), (76, 30), (74, 42), (70, 52), (58, 52), (54, 42)]), body, thick=7, flat=0.2)   # bodice
    # the staff, then the near arm raising it, the hand round the shaft
    pt.add(limb([(90, 100), (90, 2)], [2.6, 2.6]), stf, thick=1.2, seam=False)
    pt.add(limb([(76, 32), (86, 30), (89, 20)], [7, 5.4, 4.6]), sk, seam='all')
    pt.add(ell(90, 18, 3.6, 3.4), sk, cast=False)
    pt.add(blob([(48, 30), (56, 26), (64, 29), (72, 26), (80, 30), (74, 34), (64, 33), (54, 34)]), co, thick=2.4, flat=0.5)   # crystal collar
    pt.add(limb([(64, 26), (64, 22)], [4, 4]), sk, seam=False, cast=False)                                           # neck
    pt.add(blob([(57, 14), (59, 7), (64, 5), (69, 7), (71, 14), (69, 21), (64, 24), (59, 21)]), sk, thick=4)          # the face
    pt.add(blob([(56, 12), (58, 4), (64, 2), (70, 4), (72, 12), (69, 8), (64, 6), (59, 8)]), hair, thick=2, fur=0.2)  # hair framing the brow
    img = pt.render(); px = Px(img)
    spikes(px, cr, [(57, 4), (61, 1), (64, 0), (67, 1), (71, 4)], h=8, w=3, lean=0)
    spikes(px, co, [(50, 30), (54, 28)], h=6, w=3, lean=-0.6); spikes(px, co, [(78, 30), (74, 28)], h=6, w=3, lean=0.6)   # shoulder crystals
    ey = C(*f['eye']) if f.get('eye') else WHITE
    px.stamp(60, 13, ['kk..kk', 'ee..ee'], {'e': ey, 'k': PAL.darker(sk[0], 1)}); px.line([(63, 19), (65, 19)], PAL.darker(sk[0], 1))
    q = Painter(seed=420)
    q.add(poly([(90, -10), (97, 0), (90, 8), (83, 0)]), pr, thick=3, seam=False, flat=0.6)
    paste_over(px, q.render())
    for (x, y) in [(39, 58), (36, 54), (42, 54)]: px.dot(x, y, pr[-1])
    rainbow(px, (90, 0), -40, 20, 50); rainbow(px, (90, 0), 196, 224, 40)
    place()
    return px.img()


def boss_crystal(fi, f):
    def bg(s, f_, m):
        for x in (14, 120):
            s.fill((np.abs(s.xx - x) < 6) & (s.yy < 80), PAL.darker(mood_cols('crystal', m)['far'], 1))
    return card(f, 'crystal', sovereign_draw, (64, 26), glow=(64, 50, 52), horizon_y=72, bg=bg, fg=crystal_fg, avoid=lambda x, y: 50 < x < 78 and 10 < y < 36)


# ===================================================================== The Tide Mother: rising from the undertow, tentacles spread
def tide_draw(f, rim):
    place(rot=0, cx=64, cy=56, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=421, key=(-0.4, -0.8, 0.45))
    sh = R(f, 'shell', 0, default='fur_cream'); sr = R(f, 'stripe', 0, default='rust'); sk = R(f, 'skin', -1, default='water'); hd = R(f, 'hood', 0, default='water')
    un = R(f, 'under', 0, default='snow'); cor = R(f, 'coral', 0, default='cloth_pink'); ir = ramp(f.get('iris', 'gold'), None)
    from art93_c_zfix import ridges
    # the nautilus shell: a fat coil with flame stripes curving out from its heart
    shell = ell(50, 36, 32, 30)
    stripes_ = []
    for k in range(6):
        a0 = math.radians(-150 + k * 34)
        pts = [(50 + (6 + r) * math.cos(a0 + r * 0.03), 36 + (6 + r) * 0.94 * math.sin(a0 + r * 0.03)) for r in (0, 10, 20, 30)]
        stripes_.append((limb(pts, [2, 4, 6, 7]), sr, 0.0))
    pt.add(shell, sh, thick=16, marks=stripes_ + [(ell(54, 40, 9, 9), [PAL.darker(c, 1) for c in sh], 0.0)])
    # the aperture lip where the body comes out of the shell
    pt.add(blob([(70, 26), (80, 30), (84, 46), (82, 64), (72, 70), (68, 50)]), [PAL.darker(c, 1) for c in sh], thick=4)
    # tentacles: a mass reaching forward, two raised to strike, the rest groping down into the surf
    tents = [[(84, 64), (82, 76), (86, 88)], [(88, 66), (94, 78), (104, 86), (112, 86)], [(92, 66), (104, 70), (116, 70), (124, 64)],
             [(94, 62), (106, 58), (118, 50), (124, 40), (120, 34)], [(92, 58), (100, 46), (104, 34), (100, 24), (94, 22)]]
    for i, pts in enumerate(tents):
        ws = [8, 6.5, 4.6, 3, 1.8][:len(pts)] if len(pts) > 3 else [8, 5, 2]
        pt.add(limb(pts, ws, n=8), sk, thick=2.6, seam='all', bias=-0.08 if i in (0, 4) else 0.0,
               marks=[(limb([(p[0], p[1] + 1.6) for p in pts], [w * 0.35 for w in ws], n=8), un, 0.0)])
    pt.add(blob([(74, 46), (90, 46), (104, 50), (104, 60), (92, 66), (78, 64), (72, 56)]), sk, thick=8)               # the head below the hood
    pt.add(blob([(70, 34), (84, 28), (100, 32), (108, 42), (104, 50), (88, 48), (72, 46)]), hd, thick=6, fur=0.15, flow=10)  # the leathery hood
    img = pt.render(); px = Px(img)
    px.stamp(86, 48, ['.wwww.', 'wiiiiw', 'wikkiw', 'wikkiw', 'wiiiiw', '.wwww.'], {'w': WHITE, 'i': ir[3], 'k': INK})
    px.line([(84, 47), (93, 46)], PAL.darker(hd[0], 1))
    for pts in tents[1:]:                                                                                              # suckers on the undersides
        c_ = spline(pts, False, 4)
        for (x, y) in c_[2:-2:2]: px.dot(x, y + 2, un[-1])
    q = Painter(seed=422)
    for (x, y) in [(36, 14), (44, 10)]:
        for k in range(3): q.add(limb([(x, y), (x + (k - 1) * 4, y - 6 - k)], [2, 1.4]), cor, thick=1, seam=False)
    for (x, y) in [(30, 26), (70, 18), (24, 46)]: q.add(ell(x, y, 2.4, 2.4), ramp(f.get('pearl', 'petal_white'), None), thick=1.2, seam=False)
    paste_over(px, q.render())
    place()
    return px.img()


def undertow_fg(s, f, mood):
    w = water_band(s, mood, 78)
    for rr in (10, 18, 28):
        for t in np.linspace(0, 2 * math.pi, 160):
            s.fill((np.abs(s.xx - 66 - rr * 1.8 * math.cos(t)) < 0.6) & (np.abs(s.yy - 96 - rr * 0.35 * math.sin(t)) < 0.6), w[-1])


def boss_coast(fi, f):
    return card(f, 'coast', tide_draw, (88, 50), glow=(66, 46, 54), horizon_y=60, bg=lambda s, f_, m: storm_clouds(s, m, -22, 20), fg=undertow_fg,
                avoid=lambda x, y: 76 < x < 106 and 26 < y < 66)


# ===================================================================== The Harvest Warden: the last sheaf, scythe raised under the moon
def harvest_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=423, key=(-0.4, -0.8, 0.45))
    stw = R(f, 'straw', 0, default='straw'); wk = R(f, 'wicker', 0, default='wood'); pk = R(f, 'pumpkin', 0, default='cloth_orange'); rb = R(f, 'rib', 0, default='leaf_autumn')
    fire = ramp(f.get('fire', 'fire'), None); stl = ramp(f.get('steel', 'steel'), None); bm = R(f, 'beam', 0, default='wood_dark')
    crow = ramp(f.get('crow', 'cloth_black'), None)
    pt.add(limb([(56, 66), (49, 80), (46, 94)], [12, 9, 8.5]), wk, bias=-0.14, fur=0.1, seam='all')
    pt.add(blob([(38, 96), (44, 92), (52, 94), (50, 99), (40, 99)]), stw, bias=-0.14, fur=0.3, flow=0, cast=False)
    pt.add(limb([(46, 40), (36, 50), (28, 56)], [9, 7.5, 6.5]), stw, seam='all', bias=-0.12, fur=0.2, flow=200)      # far arm reaching out
    pt.add(blob([(46, 70), (42, 46), (48, 34), (80, 34), (86, 46), (82, 70), (64, 76)]), wk, thick=10, fur=0.12, flow=90,
           marks=[(poly([(40, y), (88, y), (88, y + 1.4), (40, y + 1.4)]), PAL_STEP(wk), 0.0) for y in range(38, 74, 6)])
    q_ = blob([(54, 46), (74, 46), (72, 64), (56, 64)])
    pt.add(limb([(72, 66), (80, 80), (82, 94)], [12, 9, 8.5]), wk, fur=0.1, seam='all')
    pt.add(blob([(76, 96), (82, 92), (92, 94), (90, 99), (78, 99)]), stw, fur=0.3, flow=0, cast=False)
    pt.add(blob([(42, 36), (52, 30), (64, 34), (76, 30), (86, 36), (80, 40), (64, 40), (48, 40)]), stw, thick=3, fur=0.35, flow=90)   # straw collar
    pt.add(blob([(44, 30), (46, 16), (56, 8), (72, 8), (82, 16), (84, 30), (74, 36), (54, 36)]), pk, thick=12,
           marks=[(poly([(x - 1, 6), (x + 1, 6), (x + 1.6, 38), (x - 1.6, 38)]), PAL_STEP(pk), 0.0) for x in (54, 62, 70, 78)])
    img = pt.render(); px = Px(img)
    q = Painter(seed=424, outline=False, amb=0.7)                                                                      # the fire inside: chest and face
    q.add(q_, fire, thick=3, seam=False, cast=False)
    for m in (tri((50, 22), (58, 22), (54, 15)), tri((70, 22), (78, 22), (74, 15)), blob([(50, 27), (56, 31), (64, 28), (72, 31), (78, 27), (74, 34), (64, 35), (54, 34)])):
        q.add(m, fire, thick=2, seam=False, cast=False)
    paste_over(px, q.render())
    for x in range(56, 72, 4): px.line([(x, 46), (x, 64)], wk[0])
    q2 = Painter(seed=425)
    q2.add(limb([(100, 100), (100, 10)], [2.6, 2.6]), bm, thick=1.2, seam=False)
    q2.add(blob([(100, 10), (88, 4), (72, 6), (62, 12), (76, 10), (90, 14), (100, 18)]), stl, thick=2, seam=False, flat=0.5)   # the scythe
    q2.add(limb([(80, 40), (92, 48), (99, 40)], [9, 7.5, 6.5]), stw, seam='all', fur=0.2, flow=300)                   # near arm gripping the pole
    q2.add(ell(100, 39, 4.4, 4.2), stw, fur=0.3, flow=90, cast=False)
    q2.add(ell(46, 10, 4.4, 3, -20), crow, thick=2, seam=False); q2.add(ell(42, 7, 2.4, 2.2), crow, thick=1.4, seam=False)         # a crow on its head
    paste_over(px, q2.render())
    px.dot(41, 7, C('petal_yellow', 3)); px.stamp(38, 7, ['bb'], {'b': ramp(f.get('beak', 'brass'), None)[2]})
    for (u, v) in [(-6, -2), (-6, 1), (-5, 4), (-3, 6)]: px.line([(27, 56), (27 + u, 56 + v)], stw[1])                      # twig fingers
    for (u, v) in [(3, -3), (4, 0), (3, 3)]: px.line([(100, 39), (100 + u, 39 + v)], stw[2])
    place()
    return px.img()


def boss_autumn(fi, f):
    def bg(s, f_, m):
        s.disc(104, 14, 18, C('cloth_orange', 3) if m != 'night' else C('snow', 7)); s.disc(100, 10, 4, C('cloth_orange', 2) if m != 'night' else C('snow', 6))
    return card(f, 'autumn', harvest_draw, (64, 22), glow=(64, 44, 50), horizon_y=72, bg=bg, fg=leaves_fg, moods={'base': 'dusk'},
                avoid=lambda x, y: 46 < x < 84 and 10 < y < 38)


# ===================================================================== The Elder Morel: the great fungus at the heart of the hollow
def boss_fungal(fi, f):
    def draw(f_, rim):
        g = dict(f_)
        img = morel_draw(g, rim)
        place(rot=0, cx=64, cy=60, k=1.0)
        px = Px(img); br = R(f_, 'bracket', 0, default='cloth_purple')
        q = Painter(seed=430, key=(-0.4, -0.8, 0.45))
        for (x, y, r) in [(48, 74, 5), (80, 78, 6), (52, 88, 4), (84, 66, 4)]:
            q.add(blob([(x - r, y), (x - r * 0.4, y - r * 0.55), (x + r, y - r * 0.4), (x + r * 1.1, y + 0.8), (x, y + 1.6)]), br, thick=2, seam='all')
        paste_over(px, q.render()); place()
        return px.img()
    gl = ramp(f.get('glow', 'magic_green'), None)
    def bg(s, f_, m):
        s.glow(64, 30, [56, 40], [PAL.darker(gl[1], 1), gl[0]])
    return card(f, 'fungal', draw, (63, 58), glow=None, horizon_y=74, bg=bg, fg=caps_fg, avoid=lambda x, y: 48 < x < 80 and 50 < y < 66)


# ===================================================================== The Hollow King: risen, the unmaking gathering in his hand
def hking_draw(f, rim):
    place(rot=0, cx=64, cy=60, k=1.0, dx=0, dy=0)
    pt = Painter(rim_col=rim, seed=431, key=(-0.4, -0.8, 0.45))
    body = R(f, 'body', main=True); cp = R(f, 'cape', 0, default='ink'); tr = R(f, 'trim', 0, default='magic_gold'); fc = R(f, 'face', 0, default='ink')
    cr = R(f, 'crown', -1, default='gold'); gl = ramp(f.get('glow', 'magic_gold'), None); stf = R(f, 'staff', 0, default='gold')
    cape = [(36, 30), (64, 22), (92, 30)]
    for k in range(7): cape += [(112 - k * 13, 104 + (k % 2) * 4), (108 - k * 13, 98)]
    cape += [(16, 104)]
    pt.add(poly(cape), cp, thick=14, fur=0.06, flow=90, bias=-0.06,
           marks=[(poly([(14, 98), (116, 98), (116, 108), (14, 108)]), tr, 0.0)])
    pt.add(blob([(48, 100), (46, 50), (52, 32), (76, 32), (82, 50), (80, 100)]), body, thick=10,
           marks=[(poly([(46, 34), (50, 34), (50, 100), (46, 100)]), tr, 0.0), (poly([(78, 34), (82, 34), (82, 100), (78, 100)]), tr, 0.0)])
    pt.add(limb([(50, 38), (36, 52), (30, 64)], [7, 6, 5]), body, seam='all', bias=-0.06)
    pt.add(limb([(78, 38), (94, 32), (104, 26)], [7, 6, 5]), body, seam='all')                                          # hand raised, the unmaking in it
    pt.add(blob([(52, 32), (52, 16), (58, 8), (70, 8), (76, 16), (76, 32), (64, 36)]), fc, thick=7)                     # the hood and the dark where a face was
    img = pt.render(); px = Px(img)
    spikes(px, cr, [(54, 8), (59, 5), (64, 4), (69, 5), (74, 8)], h=8, w=3.4, lean=0)
    ey = C(*f['eye']) if f.get('eye') else gl[-1]
    px.stamp(57, 18, ['ee...ee', 'eh...eh'], {'e': ey, 'h': WHITE})
    q = Painter(seed=432)
    q.add(limb([(30, 100), (30, 30)], [2.6, 2.6]), stf, thick=1.2, seam=False)
    q.add(ell(30, 26, 5, 5), gl, thick=3, seam=False)
    paste_over(px, q.render())
    q2 = Painter(seed=433, outline=False, amb=0.75); q2.add(ell(108, 22, 9, 9), gl, thick=4, seam=False, cast=False); paste_over(px, q2.render())   # the unmaking
    for a in range(0, 360, 30):
        r = math.radians(a); px.line([(108 + 11 * math.cos(r), 22 + 11 * math.sin(r)), (108 + 18 * math.cos(r), 22 + 18 * math.sin(r))], gl[2])
    px.stamp(106, 20, ['kkk', 'kkk', 'kkk'], {'k': INK})
    place()
    return px.img()


def void_bg(s, f, mood):
    gl = ramp(f.get('glow', 'magic_gold'), None)
    s.fill(s.yy < 86, C('ink', 0))
    for i, rr in enumerate((60, 48, 36)):
        for t in np.linspace(0, 2 * math.pi, 300):
            s.fill((np.abs(s.xx - 64 - rr * math.cos(t)) < 0.6) & (np.abs(s.yy - 40 - rr * 0.8 * math.sin(t)) < 0.6), gl[i])
    rng = np.random.RandomState(9)
    for i in range(20):
        x = rng.uniform(0, 134); y = rng.uniform(-20, 84); s.fill((np.abs(s.xx - x) < 0.6) & (np.abs(s.yy - y) < 0.6), gl[-1])


def boss_final(fi, f):
    return card(f, 'ruin', hking_draw, (64, 19), glow=None, horizon_y=86, bg=void_bg, avoid=lambda x, y: 50 < x < 78 and 8 < y < 30)


CARDS = {'boss_broodmother': boss_broodmother, 'boss_king_slime': boss_king_slime, 'boss_iron_warden': boss_iron_warden, 'boss_wyrm': boss_wyrm,
         'boss_lich_owl': boss_lich_owl, 'boss_hollow_stag': boss_hollow_stag, 'boss_desert': boss_desert, 'boss_volcanic': boss_volcanic,
         'boss_crystal': boss_crystal, 'boss_coast': boss_coast, 'boss_autumn': boss_autumn, 'boss_fungal': boss_fungal, 'boss_final': boss_final}
