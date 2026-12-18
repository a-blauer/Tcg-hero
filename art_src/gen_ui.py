import os, math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from forge import *
OUT = '../assets/ui'; os.makedirs(OUT, exist_ok=True); os.makedirs('../assets/fx', exist_ok=True)
C = lambda h: rgb(h) + (255,)
def blank(w, h): return np.zeros((h, w, 4), np.uint8)
def save(a, name, d=OUT): Image.fromarray(a, 'RGBA').save(f'{d}/{name}.png')
def box(a, x0, y0, x1, y1, col): a[y0:y1, x0:x1] = C(col) if isinstance(col, str) else col

def panel():
    a = blank(48, 48)
    box(a, 1, 0, 47, 48, '#241a16'); box(a, 0, 1, 48, 47, '#241a16')
    box(a, 1, 1, 47, 47, '#5a4030'); box(a, 1, 1, 47, 2, '#8a6a48'); box(a, 1, 1, 2, 47, '#7a5a40'); box(a, 1, 46, 47, 47, '#3a2a22'); box(a, 46, 1, 47, 47, '#3a2a22')
    box(a, 5, 5, 43, 43, '#241a16'); box(a, 6, 6, 42, 42, '#f0e2c0'); box(a, 6, 6, 42, 7, '#fbf3dc'); box(a, 6, 41, 42, 42, '#d8c49c'); box(a, 6, 6, 7, 42, '#f6ecd0'); box(a, 41, 6, 42, 42, '#dcc8a0')
    for (x, y) in ((2, 2), (43, 2), (2, 43), (43, 43)):
        box(a, x, y, x + 3, y + 3, '#b07a18'); a[y, x] = C('#ffe9a8'); a[y, x + 1] = C('#e8b230'); a[y + 1, x] = C('#e8b230'); a[y + 2, x + 2] = C('#7a5210')
    save(a, 'panel')
    a = blank(32, 32)
    box(a, 1, 0, 31, 32, '#14101a'); box(a, 0, 1, 32, 31, '#14101a'); box(a, 1, 1, 31, 31, '#2a2430'); box(a, 2, 2, 30, 30, '#5a4a5a'); box(a, 3, 3, 29, 29, '#2a2430')
    box(a, 3, 3, 29, 4, '#342c3c')
    for (x, y) in ((2, 2), (29, 2), (2, 29), (29, 29)): a[y, x] = C('#e8b230')
    save(a, 'panel_dark')
    a = blank(32, 32); box(a, 1, 0, 31, 32, '#241a16'); box(a, 0, 1, 32, 31, '#241a16'); box(a, 1, 1, 31, 31, '#e4d2aa'); box(a, 1, 1, 31, 2, '#c8b488'); box(a, 1, 1, 2, 31, '#c8b488'); box(a, 2, 30, 31, 31, '#f4e8c8')
    save(a, 'inset')

def button():
    for name, face, hi, lo, edge, off in (('btn', '#8a6238', '#b0844e', '#5a4030', '#241a16', 0), ('btn_hover', '#a87a44', '#d0a060', '#6a4a34', '#e8b230', 0),
                                           ('btn_down', '#6a4a30', '#5a4030', '#8a6238', '#241a16', 1), ('btn_off', '#6a6468', '#7a7478', '#4a4448', '#2a2428', 0),
                                           ('btn_gold', '#d8a028', '#ffe08a', '#a06c14', '#3a2408', 0), ('btn_gold_hover', '#f0bc40', '#fff0b0', '#b88020', '#fff0b0', 0)):
        a = blank(24, 20)
        box(a, 1, 0, 23, 20, edge); box(a, 0, 1, 24, 19, edge)
        box(a, 1, 1 + off, 23, 19, face); box(a, 1, 1 + off, 23, 2 + off, hi); box(a, 1, 1 + off, 2, 18, hi)
        if not off: box(a, 1, 16, 23, 19, lo); box(a, 1, 16, 23, 17, shade(rgb(lo), -1) + (255,))
        box(a, 22, 2 + off, 23, 18, lo)
        save(a, name)
    for name, face, top in (('tab', '#7a5a40', '#5a4030'), ('tab_on', '#f0e2c0', '#fbf3dc')):
        a = blank(24, 18); box(a, 2, 0, 22, 18, '#241a16'); box(a, 1, 1, 23, 18, '#241a16'); box(a, 0, 3, 24, 18, '#241a16')
        box(a, 2, 1, 22, 18, face); box(a, 1, 3, 23, 18, face); box(a, 2, 1, 22, 2, top); save(a, name)

def slots():
    for name, fill, sh, edge in (('slot', '#cdb88c', '#b09a70', '#241a16'), ('slot_sel', '#f6e8b8', '#e0c888', '#e8b230'), ('slot_dark', '#3a3240', '#241e2a', '#14101a')):
        a = blank(22, 22); box(a, 1, 0, 21, 22, edge); box(a, 0, 1, 22, 21, edge); box(a, 1, 1, 21, 21, fill); box(a, 1, 1, 21, 3, sh); box(a, 1, 1, 3, 21, sh); save(a, name)
    a = blank(16, 10); box(a, 1, 0, 15, 10, '#14101a'); box(a, 0, 1, 16, 9, '#14101a'); box(a, 1, 1, 15, 9, '#2a2028'); box(a, 1, 1, 15, 2, '#1c141c'); save(a, 'bar_frame')
    for name, cols in (('bar_hp', ('#ff8a7a', '#e04848', '#c0392b', '#8a2030')), ('bar_mana', ('#9ad8ff', '#4a9ae8', '#3a78c8', '#28508a')), ('bar_xp', ('#fff0a8', '#f0c040', '#d89a28', '#9a6818')),
                       ('bar_prog', ('#b8f08a', '#6ac84a', '#4aa03c', '#2f7030')), ('bar_stam', ('#a8f0e0', '#4ac8b0', '#2f9a8a', '#1e6a64'))):
        a = blank(4, 6)
        for y, c in enumerate((cols[0], cols[1], cols[1], cols[2], cols[2], cols[3])): a[y, :] = C(c)
        save(a, name)
    a = blank(18, 9)
    for i, (f, e) in enumerate((('#6ae0d0', '#1e6a64'), ('#3a3240', '#14101a'))):
        o = i * 9
        for y, (x0, x1) in enumerate(((3, 6), (2, 7), (1, 8), (0, 9), (0, 9), (1, 8), (2, 7), (3, 6), (4, 5))[:9]):
            a[y, o + x0:o + x1] = C(e)
        for y, (x0, x1) in enumerate(((0, 0), (3, 6), (2, 7), (1, 8), (1, 8), (2, 7), (3, 6), (4, 5), (0, 0))):
            if x1 > x0: a[y, o + x0:o + x1] = C(f)
        if i == 0: a[2, o + 3] = C('#e0fff8'); a[3, o + 2] = C('#e0fff8')
    save(a, 'dash_pip')

# ---------------- icons ----------------
ICONS = {}
def ic(name, fn, s=16):
    cv = Cv(s, s); fn(cv); ICONS[name] = cv.render()
def gem(cv, col, cx=8, cy=8, r=5):
    m = cv.m(col); cv.poly([(cx - r, cy - 1), (cx - r * .5, cy - r), (cx + r * .5, cy - r), (cx + r, cy - 1), (cx, cy + r + 1)], m, grad=(1.0, .3)); cv.lit[(cv.mat == m) & (cv.X < cx - 1) & (cv.Y < cy)] += .1
def i_gold(cv):
    g = cv.m('#e8b230'); p = cv.ell(8, 8.5, 5.6, 5.6, g); cv.ell(8, 8.5, 3.4, 3.4, g, flat=.45, part=p); cv.ell(8, 8.5, 2.2, 2.2, g, flat=.8, part=p)
def i_wood(cv):
    b = cv.m('#8a6238'); e = cv.m('#e0c090'); p = cv.cap(4, 11, 11, 6, 3.2, 3.2, b); cv.ell(11.4, 5.8, 3.0, 3.2, e, flat=.75, part=p); cv.ell(11.4, 5.8, 1.4, 1.5, e, flat=.5, part=p); cv.relit((cv.part == p) & (cv.mat == b) & (((cv.X + cv.Y) % 4) < 1), -.2)
def i_stone(cv):
    s = cv.m('#8a8a92'); cv.poly([(2.5, 11), (4, 5.5), (8.5, 3), (13, 6), (13.5, 11.5), (9, 13.5), (4.5, 13)], s, grad=(.9, .36)); cv.lit[(cv.mat == s) & (cv.X < 6.5)] += .12
def i_fiber(cv):
    g = cv.m('#7ab850'); t = cv.m('#c8a060'); p = None
    for x, a in ((5, -4), (8, 0), (11, 4)): p = cv.cap(8, 13, x + a * .3, 2.5, 1.4, .7, g, part=p)
    cv.rect(5.5, 9, 10.5, 11, t, .6, part=p)
def i_ore(cv):
    i_stone(cv)
    for (x, y) in ((6, 7), (9, 9), (10, 6), (7, 11)): cv.px(x, y, rgb('#f0b060')); cv.px(x + 1, y, rgb('#ffe0a0'))
def i_hide(cv):
    h = cv.m('#b07a4a'); cv.poly([(3, 3), (6, 4.5), (10, 4.5), (13, 3), (12, 7), (13.5, 12.5), (10.5, 11.5), (8, 13.5), (5.5, 11.5), (2.5, 12.5), (4, 7)], h, grad=(.82, .42)); cv.px(6, 8, cv.ramps[h][0]); cv.px(10, 9, cv.ramps[h][0])
def i_meat(cv):
    m = cv.m('#d05a4a'); b = cv.m('#f0e8d8'); p = cv.cap(4, 12.5, 7, 9.5, 1.1, 1.1, b); cv.ell(3.3, 13, 1.5, 1.5, b, part=p); cv.ell(9.5, 6.8, 4.6, 4.0, m, rot=-.6, part=p); cv.ell(10, 6.5, 2, 1.6, m, flat=.9, rot=-.6, part=p)
def i_feather(cv):
    f = cv.m('#e8eef4'); q = cv.m('#8a96a8'); p = cv.ell(8.5, 7, 6.2, 2.6, f, rot=-.9); cv.cap(3.5, 13.5, 12, 3, .6, .5, q, flat=.5, part=p)
def i_shell(cv):
    s = cv.m('#c8603a'); p = cv.ell(8, 9, 5.8, 4.6, s); cv.mat[(cv.part == p) & (cv.Y > 11.5)] = -1; cv.relit((cv.part == p) & ((cv.X % 3) < 1), -.22); cv.rect(3, 11, 13, 12.5, cv.m('#f8c8a0'), .6, part=p)
def i_gel(cv):
    g = cv.m('#6cc6d8'); p = cv.ell(8, 9.5, 5.4, 4.4, g); cv.ell(8, 12, 5.8, 2, g, part=p); cv.ell(6, 7.5, 1.4, 1.0, g, flat=.99, part=p)
def i_dust(cv):
    d = cv.m('#c8a8f0'); p = cv.ell(8, 11, 5.6, 2.8, d); cv.ell(8, 9, 3.4, 2.6, d, part=p)
    for (x, y) in ((5, 4), (11, 3), (8, 6)): cv.px(x, y, (255, 255, 255))
    cv.cap(5, 4, 8, 8, .5, .5, d, part=p); cv.cap(11, 3, 9, 8, .5, .5, d, part=p)
def i_scale(cv):
    s = cv.m('#3a9a8a'); p = None
    for (x, y) in ((5.5, 6), (10.5, 6), (8, 10)): p = cv.poly([(x - 3, y - 2.5), (x + 3, y - 2.5), (x + 3, y + .5), (x, y + 3.5), (x - 3, y + .5)], s, grad=(.92, .4), part=None)
def i_berries(cv):
    b = cv.m('#e83a5a'); l = cv.m('#4f9a44'); p = cv.cap(8, 3, 8, 6, .6, .6, l)
    cv.ell(10.5, 3.5, 2.4, 1.3, l, rot=-.4, part=p)
    for (x, y) in ((5.5, 8.5), (10.5, 8.5), (8, 11.5)): cv.ell(x, y, 2.6, 2.6, b, part=p)
def i_paper(cv):
    a = cv.m('#f6f0e0'); p = cv.poly([(4, 2.5), (10.5, 2.5), (12.5, 4.5), (12.5, 13.5), (4, 13.5)], a, grad=(.92, .62))
    for y in (6, 8, 10): cv.rect(5.5, y, 11, y + 1, a, .3, part=p)
def i_ink(cv):
    g = cv.m('#9ac8d8'); k = cv.m('#3a2a6a'); c = cv.m('#a8824e'); p = cv.ell(8, 10, 4.6, 4.2, g); cv.ell(8, 10.8, 3.6, 3.0, k, part=p); cv.rect(6.5, 3.5, 9.5, 6.5, g, .7, part=p); cv.rect(6, 2, 10, 4, c, .7, part=p)
def i_blank(cv):
    a = cv.m('#f6f0e0'); e = cv.m('#b09a70'); p = cv.rect(3.5, 1.5, 12.5, 14.5, e, .5); cv.rect(4.5, 2.5, 11.5, 13.5, a, .85, part=p); cv.rect(5.5, 3.5, 10.5, 8.5, e, .7, part=p)
def i_tether(cv):
    r = cv.m('#c8a060'); p = cv.ell(8, 8, 5.4, 5.4, r, flat=.6); cv.mat[(cv.part == p) & (((cv.X - 8) ** 2 + (cv.Y - 8) ** 2) < 10)] = -1
    cv.relit((cv.part == p) & (((cv.X + cv.Y) % 3) < 1), -.25); cv.cap(11.5, 11.5, 14, 14, 1.1, .8, r, part=p); gem(cv, '#6ae0d0', 4.5, 3.5, 2)
def i_potion(cv):
    g = cv.m('#e0f0f8'); l = cv.m('#e04848'); c = cv.m('#a8824e'); p = cv.ell(8, 10, 4.8, 4.4, g); cv.ell(8, 10.8, 3.8, 3.2, l, part=p); cv.rect(6.5, 3.5, 9.5, 6.5, g, .7, part=p); cv.rect(6, 2, 10, 4, c, .7, part=p); cv.px(6, 9, (255, 255, 255))
def i_food(cv):
    b = cv.m('#d89a50'); p = cv.ell(8, 9, 6, 4.2, b); cv.relit((cv.part == p) & (((cv.X - cv.Y) % 4) < 1) & (cv.Y < 9), .2)
def i_essence(cv):
    e = cv.m('#8a6ae8'); p = cv.ell(8, 8.5, 5, 5, e); cv.ell(6.5, 7, 1.6, 1.4, e, flat=.99, part=p); cv.cap(8, 3.5, 9.5, 1.5, 1.2, .5, e, part=p)
    cv.px(9, 10, rgb('#e0d0ff'), True)
def i_crystal(cv): gem(cv, '#f08ad8')
def i_gilt(cv):
    g = cv.m('#f0c030'); p = cv.poly([(3, 9), (8, 3), (13, 8), (9, 13), (5, 12)], g, grad=(.95, .5)); cv.relit((cv.part == p) & (((cv.X + cv.Y) % 4) < 1), -.18); cv.px(7, 5, (255, 246, 200)); cv.px(8, 6, (255, 246, 200))
def i_prism(cv):
    for (x, c) in ((5, '#8af0ff'), (8, '#ff9ae8'), (11, '#fff08a')): m = cv.m(c); cv.poly([(x - 2, 13), (x - 1.6, 6 - (x == 8) * 2), (x, 3 - (x == 8) * 2), (x + 1.6, 6 - (x == 8) * 2), (x + 2, 13)], m, grad=(.95, .45))
    cv.px(8, 3, (255, 255, 255))
def i_moon(cv):
    m = cv.m('#dfe8ff'); p = cv.ell(8, 8, 5.5, 5.5, m); cv.mat[(cv.part == p) & ((cv.X - 10.5) ** 2 + (cv.Y - 6.5) ** 2 < 17)] = -1; cv.px(5, 6, (255, 255, 255))
def i_starglass(cv):
    d = cv.m('#3a2a6a'); p = cv.poly([(8, 1.5), (10, 6), (14.5, 8), (10, 10), (8, 14.5), (6, 10), (1.5, 8), (6, 6)], d, .5); cv.ell(8, 8, 2.4, 2.4, cv.m('#c8a8ff'), flat=.95, part=p); cv.px(8, 8, (255, 255, 255)); cv.px(8, 4, (200, 170, 255)); cv.px(12, 8, (200, 170, 255))
def i_heart(cv):
    h = cv.m('#e04848'); p = cv.ell(5.5, 6.5, 3.2, 3.2, h); cv.ell(10.5, 6.5, 3.2, 3.2, h, part=p); cv.poly([(2.6, 8), (13.4, 8), (8, 14)], h, .45, part=p); cv.px(4, 5, (255, 220, 210))
def i_mana(cv):
    m = cv.m('#4a9ae8'); p = cv.ell(8, 10, 4.4, 4.2, m); cv.poly([(4.6, 8), (8, 2), (11.4, 8)], m, .7, part=p); cv.px(6, 9, (220, 240, 255))
def i_sword(cv):
    s = cv.m('#c8d4e0'); g = cv.m('#e8b230'); k = cv.m('#6a4a2e'); p = cv.cap(4, 12, 12.5, 3.5, 1.3, .6, s); cv.cap(3, 9.5, 6.5, 13, 1.0, 1.0, g, part=p); cv.cap(2.5, 13.5, 4, 12, 1.0, 1.0, k, part=p)
def i_shield(cv):
    r = cv.m('#c8d4e0'); w = cv.m('#2f7a78'); cv.poly([(3, 2.5), (13, 2.5), (13, 8.5), (8, 14), (3, 8.5)], r, grad=(.9, .45)); cv.poly([(4.5, 4), (11.5, 4), (11.5, 8), (8, 12), (4.5, 8)], w, grad=(.85, .4))
def i_boot(cv):
    b = cv.m('#7a5636'); p = cv.rect(5, 3, 9.5, 12, b, .62); cv.ell(9, 11.5, 4.5, 2.2, b, part=p); cv.rect(5, 3, 9.5, 5, b, .88, part=p)
def i_star(cv):
    s = cv.m('#f0c040'); pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; r = 6.2 if i % 2 == 0 else 2.7; pts.append((8 + math.cos(a) * r, 8.5 + math.sin(a) * r))
    cv.poly(pts, s, grad=(.95, .45))
def i_pop(cv):
    s = cv.m('#f0c8a0'); t = cv.m('#5a8ac8'); p = cv.ell(8, 5.5, 3, 3, s); cv.ell(8, 12.5, 4.6, 4, t, part=p); cv.mat[(cv.part == p) & (cv.Y > 14)] = -1
def i_house(cv):
    w = cv.m('#e8dcc0'); r = cv.m('#b0503a'); d = cv.m('#7a5636'); p = cv.rect(4, 8, 12, 14, w, .7); cv.poly([(2, 8.5), (8, 2.5), (14, 8.5)], r, grad=(.88, .5), part=p); cv.rect(7, 10.5, 9, 14, d, .5, part=p)
def i_paw(cv):
    p_ = cv.m('#7a5636'); p = cv.ell(8, 10.5, 3.4, 2.9, p_)
    for (x, y) in ((4, 6.5), (6.7, 4.5), (9.5, 4.5), (12, 6.5)): cv.ell(x, y, 1.5, 1.7, p_)
def i_egg(cv):
    e = cv.m('#f0e8d0'); p = cv.ell(8, 9, 4.4, 5.4, e); cv.ell(8, 6.5, 3.4, 4, e, part=p)
    for (x, y) in ((6, 8), (10, 10), (8, 12)): cv.px(x, y, rgb('#c8a878'))
def i_clock(cv):
    f = cv.m('#f0e8d8'); r = cv.m('#8a6238'); p = cv.ell(8, 8.5, 5.8, 5.8, r, flat=.5); cv.ell(8, 8.5, 4.4, 4.4, f, flat=.85, part=p)
    for (x, y) in ((8, 5), (8, 6), (8, 7), (8, 8), (9, 8), (10, 8)): cv.px(x, y, (40, 28, 40))
def i_lock(cv):
    b = cv.m('#e8b230'); s = cv.m('#9a9aa2'); p = cv.ell(8, 6, 3.4, 3.6, s, flat=.6); cv.mat[(cv.part == p) & (((cv.X - 8) ** 2 + (cv.Y - 6) ** 2) < 3.5)] = -1; cv.rect(4, 7.5, 12, 13.5, b, .7, part=p); cv.px(8, 10, (60, 40, 20)); cv.px(8, 11, (60, 40, 20))
def i_bag(cv):
    b = cv.m('#a8703a'); p = cv.ell(8, 10, 5.4, 4.6, b); cv.rect(5.5, 4.5, 10.5, 7, b, .8, part=p); cv.rect(5, 6.5, 11, 7.5, cv.m('#e8b230'), .7, part=p)
def i_book(cv):
    c = cv.m('#8a2a3a'); pg = cv.m('#f6f0e0'); p = cv.rect(3.5, 2.5, 12.5, 13.5, c, .6); cv.rect(11.5, 3.5, 12.5, 12.5, pg, .9, part=p); cv.rect(5.5, 5, 10, 8, cv.m('#e8b230'), .7, part=p)
def i_deck(cv):
    for i, col in enumerate(('#5a8ae8', '#9a5ae0', '#e8b230')):
        e = cv.m('#f6f0e0'); x = 2.5 + i * 2.5; y = 4.5 - i
        p = cv.rect(x, y, x + 7, y + 10, cv.m('#3a2a22'), .4); cv.rect(x + 1, y + 1, x + 6, y + 9, e, .85, part=p); cv.rect(x + 2, y + 2, x + 5, y + 5, cv.m(col), .7, part=p)
def i_gear(cv):
    g = cv.m('#9a9aa2'); p = cv.ell(8, 8, 4.4, 4.4, g)
    for i in range(8):
        a = i * math.pi / 4; cv.cap(8 + math.cos(a) * 4, 8 + math.sin(a) * 4, 8 + math.cos(a) * 6, 8 + math.sin(a) * 6, 1.1, 1.0, g, part=p)
    cv.mat[(cv.part == p) & (((cv.X - 8) ** 2 + (cv.Y - 8) ** 2) < 3)] = -1
def i_map(cv):
    m = cv.m('#e8d4a0'); p = cv.poly([(2.5, 4), (6, 2.5), (10, 4.5), (13.5, 3), (13.5, 12), (10, 13.5), (6, 11.5), (2.5, 13)], m, grad=(.9, .6)); cv.px(8, 7, rgb('#c0392b')); cv.px(9, 8, rgb('#c0392b')); cv.px(7, 8, rgb('#c0392b')); cv.px(8, 9, rgb('#c0392b')); cv.px(5, 6, rgb('#5a8a4a')); cv.px(11, 10, rgb('#5a8a4a'))
def i_hammer(cv):
    h = cv.m('#9a9aa2'); k = cv.m('#7a5636'); p = cv.cap(4, 13, 10, 6, 1.0, 1.0, k); cv.poly([(7, 2.5), (13.5, 5), (11.5, 9.5), (5.5, 6.5)], h, grad=(.9, .45), part=p)
def i_check(cv):
    g = cv.m('#4aa03c'); p = cv.cap(3.5, 8.5, 6.5, 11.5, 1.3, 1.3, g, flat=.7); cv.cap(6.5, 11.5, 12.5, 4.5, 1.3, 1.3, g, flat=.7, part=p)
def i_crit(cv):
    y = cv.m('#f0c040'); cv.poly([(9, 1.5), (4, 9), (7.5, 9), (6, 14.5), (12.5, 6.5), (9, 6.5), (11, 1.5)], y, grad=(.98, .5))
def i_sleeves(cv):
    g = cv.m('#bfe4f8'); e = cv.m('#5f8fb0')
    for i in range(3):
        x = 3.5 + i * 2; y = 4.5 - i; p = cv.rect(x, y, x + 6, y + 9, e, .5); cv.rect(x + 1, y + 1, x + 5, y + 8, g, .85 - i * .08, part=p)
    cv.px(9, 3, (255, 255, 255)); cv.px(10, 4, (255, 255, 255))
def i_binder(cv):
    c = cv.m('#2f5a8a'); p = cv.rect(3.5, 2.5, 12.5, 13.5, c, .62); cv.rect(3.5, 2.5, 5.5, 13.5, c, .38, part=p); cv.rect(7, 4.5, 11, 7.5, cv.m('#f6f0e0'), .9, part=p)
    for y in (5, 8, 11): cv.px(4, y, rgb('#d8d8e0'))
def i_playmat(cv):
    c = cv.m('#3a6a9a'); p = cv.cap(4, 11.5, 12, 4.5, 2.6, 2.6, c); cv.ell(12, 4.5, 2.2, 2.2, cv.m('#f6f0e0'), flat=.9, part=p); cv.ell(12, 4.5, 1, 1, c, flat=.3, part=p)
    cv.relit((cv.part == p) & (((cv.X + cv.Y) % 4) < 1) & (cv.X < 10.5), .18)
def i_booster(cv):
    c = cv.m('#c0392b'); f = cv.m('#e8e8f0'); p = cv.rect(4.5, 2.5, 11.5, 13.5, c, .62); cv.rect(4.5, 2.5, 11.5, 4.5, f, .85, part=p); cv.rect(4.5, 12.5, 11.5, 13.5, f, .7, part=p)
    gem(cv, '#ffd75e', 8, 8.5, 2)
def i_resin(cv):
    a_ = cv.m('#e8a030'); p = cv.ell(8, 9, 4.2, 4.8, a_); cv.poly([(6, 6), (8, 2), (10, 6)], a_, .8, part=p); cv.ell(6.8, 8, 1.1, 1.6, cv.m('#ffe8a0'), flat=.95, part=p)
def i_flint(cv):
    s = cv.m('#4a4e5a'); cv.poly([(3, 12), (5, 5), (9, 2.5), (13, 7), (11, 13), (6, 13.5)], s, grad=(1.0, .3)); cv.lit[(cv.mat == s) & (cv.X + cv.Y < 14)] += .22
def i_salt(cv):
    s = cv.m('#f0f4fa'); p = None
    for (x, y, r) in ((5.5, 10.5, 2.6), (10, 10.8, 2.4), (8, 7.2, 2.6), (6.6, 4.6, 1.5)): p = cv.rect(x - r, y - r, x + r, y + r, s, .8 - y * .02, part=p)
def i_coal(cv):
    s = cv.m('#2a2a32'); cv.poly([(2.5, 11), (4, 6), (8, 3.5), (12.5, 5.5), (13.5, 11), (9, 13.5), (4.5, 13)], s, grad=(1.1, .4))
    for (x, y) in ((6, 6), (9, 8), (5, 10)): cv.px(x, y, rgb('#8a8a9a'))
for n, f in (('resin', i_resin), ('flint', i_flint), ('salt', i_salt), ('coal', i_coal)): ic(n, f)
# ---- pigments, by the ink they make (cyan, magenta, yellow, black) and by how far from home they are found; and the four inks
def i_woad(cv):
    l = cv.m('#3f8a7a'); f = cv.m('#5a8af0'); p = cv.cap(8, 14, 8, 7, .8, .7, l)
    for (x, y, r) in ((4.5, 9, -.7), (11.5, 9, .7), (5, 12, -.3), (11, 12, .3)): cv.ell(x, y, 3.0, 1.4, l, rot=r, part=p)
    for (x, y) in ((6, 4.5), (10, 4.5), (8, 3), (8, 6)): cv.ell(x, y, 1.7, 1.6, f, part=p)
    cv.px(8, 4, rgb('#fff3b0'))
def i_azurite(cv):
    s = cv.m('#6a6e7c'); b = cv.m('#2f6fd0'); p = cv.poly([(2.5, 12.5), (4, 6), (8, 3), (12.5, 5.5), (13.5, 12), (8, 13.5)], s, grad=(1.0, .35))
    cv.repaint((cv.part == p) & (((cv.X * 1.3 + cv.Y) % 6) < 2.6) & (cv.Y > 4.5), b)
    for (x, y) in ((6, 7), (10, 9), (8, 11)): cv.px(x, y, rgb('#8ac0ff'))
def i_lapis(cv):
    gem(cv, '#1f3fb0'); 
    for (x, y) in ((6, 6), (10, 7), (8, 10), (7, 8)): cv.px(x, y, rgb('#f0c84a'))
def i_madder(cv):
    r = cv.m('#b03a4a'); l = cv.m('#4f9a44'); p = cv.cap(8, 2.5, 8, 8, .8, .9, l)
    for (x, rr) in ((5, -.5), (11, .5)): cv.ell(x, 4.5, 2.6, 1.2, l, rot=rr, part=p)
    for (x1, y1, w) in ((4, 13.5, 1.3), (8, 14, 1.5), (12, 13, 1.2), (6, 12, 1.0), (10.5, 11.5, 1.0)): cv.cap(8, 8, x1, y1, w, .5, r, part=p)
def i_carmine(cv):
    c = cv.m('#d0306a'); p = cv.ell(8, 9, 5.6, 4.8, c, cut=.2)
    for x in (4.5, 6.2, 8, 9.8, 11.5): cv.relit((cv.part == p) & (np.abs(cv.X - (8 + (x - 8) * (cv.Y - 3) / 8.0)) < .5), -.22)
    cv.rect(5.5, 12.5, 10.5, 14, c, .45, part=p); cv.px(6, 6, rgb('#ffb0c8'))
def i_marigold(cv):
    l = cv.m('#4f9a44'); o = cv.m('#f4a020'); y = cv.m('#ffd84a'); p = cv.cap(8, 14.5, 8, 9, .8, .7, l); cv.ell(11, 12, 2.4, 1.1, l, rot=.5, part=p); cv.ell(5, 12.5, 2.4, 1.1, l, rot=-.5, part=p)
    for i in range(8): a_ = i * math.tau / 8; cv.ell(8 + math.cos(a_) * 2.9, 6 + math.sin(a_) * 2.9, 1.7, 1.7, o, part=p)
    cv.ell(8, 6, 2.3, 2.3, y, part=p)
def i_sulphur(cv):
    s = cv.m('#f0d830'); p = cv.poly([(2.5, 12.5), (4.5, 7), (7, 8), (8.5, 3.5), (11, 6.5), (13.5, 12), (8, 13.5)], s, grad=(1.05, .45)); cv.relit((cv.part == p) & (cv.X > 9.5), -.14)
    for (x, y) in ((6, 10), (9, 6), (11, 10)): cv.px(x, y, rgb('#fffbd0'))
def i_saffron(cv):
    v = cv.m('#8a5ad0'); l = cv.m('#4f9a44'); t = cv.m('#ff6a2a'); p = cv.cap(8, 14.5, 8, 9, .7, .7, l)
    for (x, rr) in ((5, -.35), (8, 0), (11, .35)): cv.ell(x, 6, 2.0, 3.8, v, rot=rr, part=p)
    for x in (6.6, 8, 9.4): cv.cap(8, 7.5, x, 2.2, .5, .5, t, part=p)
def i_soot(cv):
    s = cv.m('#3a363c'); p = cv.ell(8, 11, 5.8, 2.9, s); cv.ell(7.5, 8.5, 3.6, 2.8, s, part=p)
    for (x, y) in ((5, 10), (9, 8), (11, 11), (7, 12)): cv.px(x, y, rgb('#78747c'))
def i_jet(cv):
    gem(cv, '#18141c'); cv.px(6, 6, rgb('#ffffff')); cv.px(7, 5, rgb('#c8c8d8')); cv.px(10, 9, rgb('#6a6a7a'))
def _inkpot(col, hi):
    def f(cv):
        g = cv.m('#bcd0d8'); k = cv.m(col); c = cv.m('#a8824e'); p = cv.ell(8, 10, 4.8, 4.3, g); cv.ell(8, 10.8, 3.8, 3.1, k, part=p); cv.rect(6.5, 3.5, 9.5, 6.5, g, .7, part=p); cv.rect(6, 2, 10, 4, c, .7, part=p); cv.px(6, 9, rgb(hi))
    return f
for n, f in (('woad', i_woad), ('azurite', i_azurite), ('lapis', i_lapis), ('madder', i_madder), ('carmine', i_carmine), ('marigold', i_marigold), ('sulphur', i_sulphur), ('saffron', i_saffron), ('soot', i_soot), ('jet', i_jet),
             ('ink_c', _inkpot('#19a8d8', '#bff0ff')), ('ink_m', _inkpot('#d81f8a', '#ffc0e4')), ('ink_y', _inkpot('#f4d020', '#fffbd0')), ('ink_k', _inkpot('#1c1a22', '#8a8a9a'))): ic(n, f)
for n, f in (('gold', i_gold), ('wood', i_wood), ('stone', i_stone), ('fiber', i_fiber), ('ore', i_ore), ('crystal', i_crystal), ('hide', i_hide), ('meat', i_meat), ('feather', i_feather), ('shell', i_shell),
             ('gel', i_gel), ('dust', i_dust), ('scale', i_scale), ('berries', i_berries), ('paper', i_paper), ('ink', i_ink), ('blank_card', i_blank), ('tether', i_tether), ('potion', i_potion), ('food', i_food),
             ('essence', i_essence), ('gilt_leaf', i_gilt), ('prism_glass', i_prism), ('moonsilver', i_moon), ('starglass', i_starglass), ('heart', i_heart), ('mana', i_mana), ('sword', i_sword), ('shield', i_shield), ('boot', i_boot), ('star', i_star), ('pop', i_pop), ('house', i_house), ('paw', i_paw),
             ('egg', i_egg), ('clock', i_clock), ('lock', i_lock), ('bag', i_bag), ('book', i_book), ('deck', i_deck), ('gear', i_gear), ('map', i_map), ('hammer', i_hammer), ('check', i_check), ('crit', i_crit), ('sleeves', i_sleeves), ('binder', i_binder), ('playmat', i_playmat), ('booster', i_booster)):
    ic(n, f)
# element icons (10x10 drawn on 16 canvas, centred)
def e_nature(cv): l = cv.m('#5ab84a'); p = cv.ell(8, 8, 5, 3, l, rot=-.8); cv.cap(4.5, 12, 11.5, 4.5, .5, .5, l, flat=.3, part=p)
def e_earth(cv): i_stone(cv)
def e_fire(cv): f = cv.m('#f07a2a'); p = cv.ell(8, 10, 4, 4, f); cv.poly([(4.3, 9), (7, 2), (9, 6), (11, 4), (11.7, 9)], f, .7, part=p); cv.ell(8, 11, 1.8, 2, cv.m('#ffd75e'), flat=.95, part=p)
def e_frost(cv):
    f = cv.m('#a8e0f8'); p = None
    for i in range(3):
        a = i * math.pi / 3; p = cv.cap(8 - math.cos(a) * 5.5, 8 - math.sin(a) * 5.5, 8 + math.cos(a) * 5.5, 8 + math.sin(a) * 5.5, .9, .9, f, flat=.8, part=p)
def e_water(cv): i_mana(cv)
def e_storm(cv): i_crit(cv)
def e_crystal(cv): gem(cv, '#8ae0f0')
def e_shadow(cv): s = cv.m('#7a5ab0'); p = cv.ell(8, 8, 5.4, 5.4, s); cv.mat[(cv.part == p) & (((cv.X - 10.5) ** 2 + (cv.Y - 6.5) ** 2) < 17)] = -1
for n, f in (('nature', e_nature), ('earth', e_earth), ('fire', e_fire), ('frost', e_frost), ('water', e_water), ('storm', e_storm), ('crystal', e_crystal), ('shadow', e_shadow)): ic('el_' + n, f)
# ---- gear: every weapon and every piece of armour has a picture of its own, in the colour of its grade
GRADE = ['', '#a8743e', '#c8d4e0', '#e8b230', '#6ad0d8', '#a8c0ff', '#b08af0']          # hide, iron, gilt, prism, moonsilver, starglass
BLADE = ['', '#a89e92', '#c8d4e0', '#f0c850', '#7ae0e8', '#b8ccff', '#c09af8']          # what a blade of each grade is made of
TRIM = ['', '#6a4a2e', '#6a4a2e', '#8a3a2a', '#2f7a78', '#4a5a98', '#5a3a98']           # grips, straps, linings
def w_sword(t):
    def fn(cv):
        s = cv.m(BLADE[t]); g = cv.m(GRADE[max(2, t)] if t != 2 else '#e8b230'); k = cv.m(TRIM[t])
        p = cv.cap(3.5, 12.5, 11.5, 4.5, 1.25, .55, s); cv.cap(2.6, 10, 6, 13.4, .95, .95, g, part=p); cv.cap(1.8, 14.2, 3.2, 12.8, .9, .9, k, part=p)
        sh = cv.ell(11.2, 11.2, 3.4, 3.6, cv.m(TRIM[t] if t > 1 else '#8a6a44')); cv.ell(11.2, 11.2, 1.3, 1.4, g, flat=.9, part=sh)
    return fn
def w_greatsword(t):
    def fn(cv):
        s = cv.m(BLADE[t]); g = cv.m(GRADE[max(2, t)] if t != 2 else '#e8b230'); k = cv.m(TRIM[t])
        p = cv.cap(4.2, 11.8, 13.2, 2.8, 2.0, .9, s); cv.cap(1.6, 9.2, 6.8, 14.4, 1.05, 1.05, g, part=p); cv.cap(1.4, 14.6, 3.6, 12.4, 1.0, 1.0, k, part=p)
        if t >= 4: cv.cap(6.2, 9.8, 11.4, 4.6, .45, .3, cv.m('#ffffff'), flat=.95, part=p)
    return fn
def w_dagger(t):
    def fn(cv):
        s = cv.m(BLADE[t]); g = cv.m(GRADE[max(2, t)] if t != 2 else '#e8b230'); k = cv.m(TRIM[t])
        for (x0, y0, x1, y1) in ((1.8, 11.2, 8.6, 2.6), (7.2, 14.0, 14.0, 5.4)):                                 # two daggers, side by side
            dx, dy = x1 - x0, y1 - y0; p = cv.cap(x0 + dx * .36, y0 + dy * .36, x1, y1, 1.1, .35, s); cv.cap(x0 + dx * .3 - 1.5, y0 + dy * .3 - 1.2, x0 + dx * .3 + 1.5, y0 + dy * .3 + 1.2, .75, .75, g, part=p); cv.cap(x0, y0, x0 + dx * .24, y0 + dy * .24, .85, .85, k, part=p)
    return fn
def w_crossbow(t):
    def fn(cv):
        s = cv.m(BLADE[t]); k = cv.m('#7a5636' if t < 4 else TRIM[t]); g = cv.m(GRADE[max(2, t)] if t != 2 else '#e8b230')
        p = cv.cap(8, 14.2, 8, 5.0, 1.3, 1.05, k); cv.cap(9.2, 11.0, 10.2, 12.4, .55, .45, k, part=p)              # the stock, upright, and its trigger
        cv.cap(2.4, 8.2, 13.6, 8.2, .32, .32, cv.m('#3a2c24'), flat=.9, part=p)                                   # the string
        pts = [(2.4, 8.2), (4.0, 5.2), (8, 3.8), (12.0, 5.2), (13.6, 8.2)]
        for a_, b_ in zip(pts, pts[1:]): cv.cap(a_[0], a_[1], b_[0], b_[1], .85, .85, s, part=p)                    # the bow: an arch across the front
        cv.cap(8, 8.0, 8, 2.6, .4, .4, g, flat=.9, part=p); cv.poly([(6.8, 2.8), (8, .8), (9.2, 2.8)], g, part=p)   # the bolt
    return fn
def g_head(t):
    def fn(cv):
        b = cv.m(GRADE[t]); k = cv.m(TRIM[t])
        if t == 1:
            p = cv.ell(8, 8.4, 5.2, 4.6, b, cut=.3); cv.rect(2.8, 9.6, 13.2, 11.4, k, .7, part=p); cv.cap(8, 3.8, 8, 3.0, .9, .7, k, part=p); return
        p = cv.ell(8, 6.6, 5.0, 4.4, b, cut=.3); cv.rect(3.0, 6.6, 13.0, 13.6, b, .62, part=p)                    # the dome, and the guard round the face
        dk = cv.m('#241a22'); cv.rect(4.8, 7.8, 11.2, 9.4, dk, .5, part=p); cv.rect(7.2, 9.4, 8.8, 13.6, dk, .5, part=p)      # a T of dark: the eyes and the gap down to the chin
        cv.rect(7.4, 2.4, 8.6, 7.6, b, .95, part=p)
        if t >= 3: cv.cap(8, 2.6, 8, 1.0, .95, .5, cv.m('#c0392b' if t == 3 else '#ffffff'), part=p)
    return fn
def g_body(t):
    def fn(cv):
        b = cv.m(GRADE[t]); k = cv.m(TRIM[t]); p = cv.poly([(3.2, 3.4), (6, 2.4), (8, 3.6), (10, 2.4), (12.8, 3.4), (12.2, 8), (11.2, 13.4), (4.8, 13.4), (3.8, 8)], b, grad=(.92, .5))
        cv.ell(3.2, 4.4, 2.0, 1.8, b, part=p); cv.ell(12.8, 4.4, 2.0, 1.8, b, part=p); cv.rect(4.8, 11.4, 11.2, 12.4, k, .6, part=p)
        if t >= 2: cv.rect(7.5, 4.4, 8.5, 11.2, b, .95, part=p)
        if t >= 4: gem(cv, '#ffffff' if t > 4 else '#f08ad8', 8, 7, 1.6)
    return fn
def g_hands(t):
    def fn(cv):
        b = cv.m(GRADE[t]); k = cv.m(TRIM[t]); p = cv.rect(5, 3.2, 11.4, 9.4, b, .7); cv.ell(8.2, 3.6, 3.2, 1.8, b, part=p); cv.cap(4.2, 6.6, 3.4, 4.2, 1.15, .95, b, part=p)
        cv.rect(4.6, 9.4, 11.8, 13.4, b if t > 1 else k, .5, part=p); cv.rect(4.6, 9.4, 11.8, 10.3, k, .8, part=p)
        if t >= 2:
            for x in (6.6, 8.2, 9.8): cv.rect(x - .15, 3.0, x + .15, 6.4, cv.m('#241a22'), .5, part=p)
    return fn
def g_feet(t):
    def fn(cv):
        b = cv.m(GRADE[t]); k = cv.m(TRIM[t]); p = cv.rect(5, 2.6, 9.6, 12, b, .62); cv.ell(9.4, 11.4, 4.6, 2.3, b, part=p); cv.rect(5, 2.6, 9.6, 4.4, k if t == 1 else b, .9, part=p); cv.rect(4.6, 13.0, 14.0, 14.0, cv.m('#3a2c24'), .5, part=p)
        if t >= 2: cv.rect(5, 7.0, 9.6, 7.9, k, .7, part=p)
    return fn
def g_charm(t):
    def fn(cv):
        c = cv.m('#c8b48a' if t < 3 else GRADE[t]); p = None
        for (x0, y0, x1, y1) in ((4, 2, 8, 6.2), (12, 2, 8, 6.2)): p = cv.cap(x0, y0, x1, y1, .4, .4, cv.m('#8a744e'), flat=.9, part=p)
        if t == 1:
            l = cv.m('#5ab84a')
            for (dx, dy) in ((-1.9, -1.4), (1.9, -1.4), (-1.9, 1.6), (1.9, 1.6)): cv.ell(8 + dx, 10 + dy, 2.0, 1.8, l, part=p)
        elif t == 2: d = cv.ell(8, 10.2, 3.6, 3.6, cv.m(GRADE[2]), part=p); cv.rect(6.2, 9.8, 9.8, 10.6, cv.m('#6a7480'), .5, part=d)
        elif t == 3: d = cv.ell(8, 10.2, 3.8, 3.8, c, part=p); cv.ell(8, 10.2, 2.0, 2.0, cv.m('#f8e08a'), flat=.9, part=d)
        elif t == 4: d = cv.ell(8, 10.2, 3.8, 3.8, cv.m('#e8b230'), part=p); cv.ell(8, 10.2, 2.6, 2.6, cv.m('#6ad0d8'), part=d); cv.ell(7.2, 9.4, .8, .8, cv.m('#ffffff'), flat=.95, part=d)
        elif t == 5: d = cv.ell(8, 10.2, 3.8, 3.8, c, part=p); cv.ell(9.4, 9.4, 2.9, 2.9, cv.m('#2a3454'), flat=.9, part=d)
        else:
            d = cv.ell(8, 10.2, 4.0, 4.0, cv.m('#3a2c5a'), part=p)
            for i in range(4): a = i * math.pi / 2 + .0; cv.cap(8, 10.2, 8 + math.cos(a) * 3.2, 10.2 + math.sin(a) * 3.2, .7, .15, c, flat=.9, part=d)
    return fn
for t in range(1, 7):
    for nm, mk in (('sword', w_sword), ('greatsword', w_greatsword), ('dagger', w_dagger), ('crossbow', w_crossbow)): ic('w_%s_%d' % (nm, t), mk(t))
    for nm, mk in (('head', g_head), ('body', g_body), ('hands', g_hands), ('feet', g_feet), ('charm', g_charm)): ic('g_%s_%d' % (nm, t), mk(t))
names = list(ICONS); atlas = Image.new('RGBA', (16 * 10, 16 * ((len(names) + 9) // 10)))
imeta = {}
for i, n in enumerate(names): atlas.paste(ICONS[n], ((i % 10) * 16, (i // 10) * 16)); imeta[n] = [(i % 10) * 16, (i // 10) * 16]
atlas.save(f'{OUT}/icons.png'); json.dump(imeta, open('../data/icons.json', 'w'))

# ---------------- cards ----------------
RAR = [('#9a9aa2', '#d8d8e0', '#5a5a64'), ('#5aa85a', '#a8e8a0', '#2f6a3a'), ('#4a8ae0', '#a8d0ff', '#284a8a'), ('#a05ae0', '#e0b8ff', '#5a2a8a'), ('#e8b230', '#fff0b0', '#8a5a10')]
CW, CH = 136, 226
def frame(a, ox, w, h, base, hi, lo, bw):
    box(a, ox + 2, 0, ox + w - 2, h, '#1a1220'); box(a, ox, 2, ox + w, h - 2, '#1a1220'); box(a, ox + 1, 1, ox + w - 1, h - 1, '#1a1220')
    box(a, ox + 2, 1, ox + w - 2, h - 1, base); box(a, ox + 1, 2, ox + w - 1, h - 2, base)
    box(a, ox + 2, 1, ox + w - 2, 2, hi); box(a, ox + 1, 2, ox + 2, h - 2, hi); box(a, ox + 2, h - 2, ox + w - 2, h - 1, lo); box(a, ox + w - 2, 2, ox + w - 1, h - 2, lo)
    box(a, ox + bw, bw, ox + w - bw, h - bw, '#1a1220')
def card(i):
    base, hi, lo = RAR[i]; a = blank(CW, CH); frame(a, 0, CW, CH, base, hi, lo, 5)
    def parch(y0, y1):
        box(a, 6, y0, CW - 6, y1, '#f0e2c0'); box(a, 6, y0, CW - 6, y0 + 1, '#fbf3dc'); box(a, 6, y1 - 1, CW - 6, y1, '#d8c49c')
    parch(6, 21); box(a, 6, 22, CW - 6, 96, (0, 0, 0, 0)); parch(97, 110); parch(111, CH - 6)
    for (x, y) in ((6, 22), (CW - 10, 22), (6, 92), (CW - 10, 92)): box(a, x, y, x + 4, y + 4, lo)
    box(a, 8, 24, CW - 8, 94, (0, 0, 0, 0)); box(a, 7, 23, CW - 7, 95, (0, 0, 0, 0))
    for (x, y) in ((6, 22), (CW - 7, 22), (6, 95), (CW - 7, 95)): a[y, x] = C(hi)
    for (x, y) in ((6, 22), (CW - 10, 22)): box(a, x, y, x + 4, y + 1, lo); box(a, x if x == 6 else x + 3, y, (x if x == 6 else x + 3) + 1, y + 4, lo)
    for (x, y) in ((6, 92), (CW - 10, 92)): box(a, x, y + 3, x + 4, y + 4, lo); box(a, x if x == 6 else x + 3, y, (x if x == 6 else x + 3) + 1, y + 4, lo)
    if i >= 2:
        for x in range(10, CW - 8, 8): a[2, x] = C(hi); a[CH - 3, x] = C(hi)
    if i >= 3:
        for y in range(10, CH - 8, 8): a[y, 2] = C(hi); a[y, CW - 3] = C(hi)
    if i == 4:
        for (x, y) in ((3, 3), (CW - 4, 3), (3, CH - 4), (CW - 4, CH - 4)): a[y, x] = C('#ffffff')
    return a
cards = blank(CW * 6, CH)
for i in range(5): cards[:, i * CW:(i + 1) * CW] = card(i)
b = blank(CW, CH); frame(b, 0, CW, CH, '#1e5a5c', '#3a8a86', '#123c40', 5); box(b, 6, 6, CW - 6, CH - 6, '#e8b230'); box(b, 8, 8, CW - 8, CH - 8, '#2f7a78')
for y in range(9, CH - 9):
    for x in range(9, CW - 9):
        if (x + y) % 10 == 0 or (x - y) % 10 == 0: b[y, x] = C('#3a8a86')
cards[:, 5 * CW:] = b
cim = Image.fromarray(cards, 'RGBA'); pw = Image.open('../assets/ui/icons.png').crop((imeta['paw'][0], imeta['paw'][1], imeta['paw'][0] + 16, imeta['paw'][1] + 16)).resize((32, 32), Image.NEAREST)
disc = Cv(56, 56); dm = disc.m('#f6e8b8'); disc.ell(28, 28, 24, 24, dm); cim.alpha_composite(disc.render(), (5 * CW + 40, 74)); cim.alpha_composite(pw, (5 * CW + 52, 86))
cim.save(f'{OUT}/cards.png')
TW, TH = 40, 52
th = blank(TW * 6, TH)
for i, (base, hi, lo) in enumerate(RAR):
    frame(th, i * TW, TW, TH, base, hi, lo, 3); box(th, i * TW + 4, 4, i * TW + TW - 4, TH - 4, (0, 0, 0, 0))
frame(th, 5 * TW, TW, TH, '#5a4a5a', '#7a6a7a', '#3a2e3a', 3); box(th, 5 * TW + 4, 4, 5 * TW + TW - 4, TH - 4, '#2a2430')
save(th, 'card_thumbs')
# cursors
cur = blank(16, 16)
for y, row in enumerate(("X.........", "XX........", "XoX.......", "XooX......", "XoooX.....", "XooooX....", "XoooooX...", "XooooooX..", "XoooXXXX..", "XoXoX.....", "XX.XoX....", "X..XoX....", "....XX....")):
    for x, ch in enumerate(row):
        if ch == 'X': cur[y, x] = C('#241a16')
        elif ch == 'o': cur[y, x] = C('#f6ecd0')
save(cur, 'cursor')
ch_ = blank(15, 15)
for i in (0, 1, 2, 3, 11, 12, 13, 14):
    for d in (-1, 0, 1):
        ch_[7 + d, i] = C('#241a16'); ch_[i, 7 + d] = C('#241a16')
for i in (1, 2, 12, 13): ch_[7, i] = C('#fff6d8'); ch_[i, 7] = C('#fff6d8')
ch_[7, 7] = C('#fff6d8'); save(ch_, 'crosshair')

# ---------------- fx ----------------
def slash():
    fr = []
    for f in range(5):
        a = blank(64, 64); t = f / 4
        for y in range(64):
            for x in range(64):
                dx, dy = x - 6.5, y - 31.5; d = math.hypot(dx, dy); an = math.atan2(dy, dx)
                lead = -1.25 + t * 2.7; tail = lead - (1.5 - t * .9)
                if tail < an < lead and d > 14:
                    u = (an - tail) / (lead - tail); outer = 50 - 0 * u; inner = outer - (2 + 13 * u * (1 - t * .8))
                    if inner < d < outer:
                        v = (d - inner) / (outer - inner)
                        col = '#ffffff' if v > .55 and u > .35 else ('#d8f4ff' if v > .25 else '#8ac8f0')
                        a[y, x] = C(col)
        fr.append(Image.fromarray(a, 'RGBA'))
    sheet(fr).save('../assets/fx/slash.png')
def burst(name, n, size, cols, rays=8, ring=False):
    fr = []
    for f in range(n):
        a = blank(size, size); t = (f + .5) / n; c = size / 2 - .5
        for y in range(size):
            for x in range(size):
                dx, dy = x - c, y - c; d = math.hypot(dx, dy); an = math.atan2(dy, dx)
                R = (size / 2 - 1) * (0.35 + .65 * t)
                if ring:
                    w = max(.7, 2.6 * (1 - t))
                    if abs(d - R) < w: a[y, x] = C(cols[min(len(cols) - 1, int(t * len(cols)))])
                else:
                    spoke = abs(((an / (math.pi * 2) * rays) % 1) - .5) * 2
                    if d < R and d > R * t * .9 and spoke > .45 + t * .3: a[y, x] = C(cols[0] if d < R * .6 else cols[1])
                    if d < (1 - t) * size * .22: a[y, x] = C(cols[0])
        fr.append(Image.fromarray(a, 'RGBA'))
    sheet(fr).save(f'../assets/fx/{name}.png')
slash(); burst('hit', 4, 24, ('#ffffff', '#ffe08a')); burst('ring', 5, 32, ('#ffffff', '#d8f4ff', '#8ac8f0'), ring=True)
fr = []
for f in range(4):
    cv = Cv(16, 16); m = cv.m('#e8dcc0'); t = f / 3
    for i in range(5):
        a = i * 1.26 + .3; r = 2 + t * 4.5; cv.ell(8 + math.cos(a) * r, 9 + math.sin(a) * r * .6 - t * 2, 2.6 * (1 - t * .75) + .3, 2.3 * (1 - t * .75) + .3, m, flat=.75)
    fr.append(cv.render(outline=False))
sheet(fr).save('../assets/fx/dust.png')
sp = blank(21, 7)
for f, pts in enumerate((((3, 3),), ((3, 3), (2, 3), (4, 3), (3, 2), (3, 4)), ((3, 3), (1, 3), (5, 3), (3, 1), (3, 5), (2, 3), (4, 3), (3, 2), (3, 4), (3, 0), (3, 6), (0, 3), (6, 3)))):
    for (x, y) in pts: sp[y, f * 7 + x] = C('#ffffff')
save(sp, 'sparkle', '../assets/fx')
sh = blank(32, 12)
for y in range(12):
    for x in range(32):
        if ((x - 15.5) / 15.5) ** 2 + ((y - 5.5) / 5.5) ** 2 <= 1: sh[y, x] = (20, 14, 30, 90)
save(sh, 'shadow', '../assets/fx')
orb = Cv(12, 12); om = orb.m('#f0f0f0'); orb.ell(6, 6, 4, 4, om); orb.ell(5.4, 5.4, 1.6, 1.6, om, flat=.99); orb.render().save('../assets/fx/orb.png')
nd = blank(10, 3); nd[1, 0:9] = C('#f0f0f0'); nd[0, 5:9] = C('#ffffff'); nd[2, 5:9] = C('#c8c8c8'); nd[1, 9] = C('#ffffff'); save(nd, 'needle', '../assets/fx')
gl = blank(64, 64)
for y in range(64):
    for x in range(64):
        d = math.hypot(x - 31.5, y - 31.5) / 31.5
        lv = 0 if d > 1 else (60 if d > .75 else 110 if d > .5 else 170 if d > .25 else 230)
        gl[y, x] = (255, 255, 255, lv) if lv else (0, 0, 0, 0)
save(gl, 'light', '../assets/fx')
px1 = blank(2, 2); px1[:] = (255, 255, 255, 255); save(px1, 'px', '../assets/fx')
ex = blank(6, 12)
for y in range(8): ex[y, 2:4] = C('#ffe08a')
ex[10:12, 2:4] = C('#ffe08a')
for y in range(12):
    for x in range(6):
        if ex[y, x, 3] == 0 and any(0 <= y + dy < 12 and 0 <= x + dx < 6 and tuple(ex[y + dy, x + dx]) == C('#ffe08a') for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0))): ex[y, x] = C('#3a2408')
save(ex, 'alert', '../assets/fx')

panel(); button(); slots()
preview(atlas, 4, (240, 226, 192)).save('/tmp/icons.png')
preview(cim, 2, (60, 50, 70)).save('/tmp/cards.png')

# ---- v11: cleaner window chrome. A calmer panel, a title band, cards for grouping, small tool buttons, a close button, chips.
def chrome():
    a = blank(48, 48)                                             # the window: a slim dark-wood frame round warm paper, soft shadow under the top edge
    box(a, 2, 0, 46, 48, '#1a1220'); box(a, 0, 2, 48, 46, '#1a1220'); box(a, 1, 1, 47, 47, '#1a1220')
    box(a, 2, 1, 46, 47, '#4a3226'); box(a, 1, 2, 47, 46, '#4a3226'); box(a, 2, 1, 46, 2, '#7a563a'); box(a, 1, 2, 2, 46, '#6a4a34'); box(a, 2, 46, 46, 47, '#2e2018'); box(a, 46, 2, 47, 46, '#2e2018')
    box(a, 4, 4, 44, 44, '#1a1220'); box(a, 5, 5, 43, 43, '#f4e8cc'); box(a, 5, 5, 43, 6, '#d8c8a4'); box(a, 5, 6, 43, 7, '#e8dab8'); box(a, 5, 42, 43, 43, '#fbf3dc')
    save(a, 'panel')
    a = blank(24, 24)                                             # the title band
    box(a, 1, 0, 23, 24, '#1a1220'); box(a, 0, 1, 24, 23, '#1a1220'); box(a, 1, 1, 23, 23, '#3a2c3a'); box(a, 1, 1, 23, 2, '#5a4658'); box(a, 1, 20, 23, 23, '#2a2030'); box(a, 1, 20, 23, 21, '#e8b230')
    save(a, 'head')
    a = blank(24, 24)                                             # a card: one group of related things
    box(a, 1, 0, 23, 24, '#b8a47c'); box(a, 0, 1, 24, 23, '#b8a47c'); box(a, 1, 1, 23, 23, '#fbf3dc'); box(a, 1, 21, 23, 23, '#eadcb8'); box(a, 1, 1, 23, 2, '#fffaf0')
    save(a, 'card')
    for name, face, hi, lo, edge in (('btn_small', '#e8dab8', '#fbf3dc', '#c8b488', '#8a744e'), ('btn_small_hover', '#fbf3dc', '#ffffff', '#d8c49c', '#b07a18'), ('btn_small_down', '#d8c49c', '#c8b488', '#e8dab8', '#6a5436'),
                                     ('btn_close', '#a8483a', '#d0705c', '#7a2e26', '#1a1220'), ('btn_close_hover', '#c85a48', '#f09078', '#8a3228', '#ffe08a')):
        a = blank(16, 16); box(a, 1, 0, 15, 16, edge); box(a, 0, 1, 16, 15, edge); box(a, 1, 1, 15, 15, face); box(a, 1, 1, 15, 2, hi); box(a, 1, 13, 15, 15, lo)
        save(a, name)
    for name, col in (('chip', '#2a2030'), ('chip_good', '#2e5a34'), ('chip_warn', '#7a5210'), ('chip_bad', '#7a2e26')):
        a = blank(16, 12); box(a, 2, 0, 14, 12, C(col)); box(a, 1, 1, 15, 11, C(col)); box(a, 0, 2, 16, 10, C(col)); box(a, 2, 1, 14, 2, shade(rgb(col), 2) + (255,))
        save(a, name)
chrome()
