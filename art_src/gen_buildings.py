import os, math, json
import numpy as np
from forge import *
OUT = '../assets/buildings'; os.makedirs(OUT, exist_ok=True)

def house(w, h, roof='#b0503a', wall='plaster', rh=.5, door=True, win=2, chimney=False, sign=None, banner=None, tower=False, seed=0, door_x=None, wide_door=False):
    cv = Cv(w, h); gy = h - 2.5
    wm = cv.m({'plaster': '#e8dcc0', 'wood': '#a8824e', 'stone': '#9a9aa2', 'dark': '#6a5a52'}[wall])
    beam = cv.m('#5a4030'); stone = cv.m('#8a8a92'); rf = cv.m(roof); dr = cv.m('#7a5636'); gl = cv.m('#ffd884'); fr = cv.m('#4a3226')
    x0, x1 = 4.5, w - 4.5; ry = gy - (gy - 3) * (1 - rh)        # wall top / roof bottom
    wl = cv.rect(x0, ry - 2, x1, gy, wm, .66)
    cv.relit((cv.part == wl) & (cv.Y < ry + 3), -.2)                     # eave shadow
    cv.rect(x0, gy - 3, x1, gy, stone, .5, part=wl)
    cv.relit((cv.part == wl) & (cv.mat == stone) & (((cv.X + (cv.Y.astype(int) % 2) * 3) % 6) < 1), -.2)
    if wall in ('plaster',):
        for x in (x0, x1 - 2, (x0 + x1) / 2 - 1): cv.rect(x, ry - 2, x + 2, gy - 3, beam, .5, part=wl)
        cv.rect(x0, (ry + gy) / 2 - 2, x1, (ry + gy) / 2 - .5, beam, .5, part=wl)
    elif wall == 'wood':
        cv.relit((cv.part == wl) & (cv.mat == wm) & ((cv.Y % 4) < 1), -.2)
    elif wall in ('stone', 'dark'):
        cv.relit((cv.part == wl) & (cv.mat == wm) & ((cv.Y % 4) < 1), -.18)
        cv.relit((cv.part == wl) & (cv.mat == wm) & (((cv.X + (cv.Y // 4 % 2) * 4) % 8) < 1), -.18)
    # roof: front slope with shingle rows
    top = 3.5; ov = 3
    rp = cv.poly([(x0 - ov, ry + 1.5), (x0 + (4 if not tower else 1), top), (x1 - (4 if not tower else 1), top), (x1 + ov, ry + 1.5)], rf, grad=(.82, .46))
    sel = cv.part == rp
    cv.relit(sel & (((cv.Y - top) % 4) < 1), -.2)
    cv.relit(sel & ((((cv.Y - top) // 4) % 2 * 3 + cv.X) % 6 < 1) & (((cv.Y - top) % 4) >= 1), -.1)
    cv.lit[sel & (cv.Y < top + 1.5)] = .97
    cv.lit[sel & (cv.Y > ry - .2)] -= .22
    if chimney:
        c = cv.rect(x1 - 11, top - 2.5, x1 - 6, top + 6, stone, .6); cv.rect(x1 - 12, top - 3.5, x1 - 5, top - 1.5, stone, .85, part=c)
    dx = door_x if door_x is not None else (x0 + x1) / 2 + (w * .16 if win else 0)
    if door:
        dw = 4.5 if not wide_door else 7
        d = cv.rect(dx - dw, gy - 13, dx + dw, gy - 0, fr, .4); cv.rect(dx - dw + 1, gy - 12, dx + dw - 1, gy, dr, .62, part=d)
        cv.relit((cv.part == d) & (cv.mat == dr) & ((cv.X % 3) < 1), -.18); cv.px(dx + dw - 3, gy - 6, rgb('#f0c040'))
        cv.rect(dx - dw - 1, gy - .5, dx + dw + 1, gy + 1.5, stone, .8)                                    # a worn stone step
        cv.rect(dx - dw, gy - 14, dx + dw, gy - 13, beam, .7, part=d)                                      # a lintel over the door
        lx = dx - dw - 3 if dx - dw - 3 > x0 + 1 else dx + dw + 2                                          # and a lantern on the wall beside it
        cv.rect(lx, gy - 12, lx + 2, gy - 8, fr, .5); cv.px(lx + .5, gy - 10.5, rgb('#ffe9a8'), True); cv.px(lx + .5, gy - 13, rgb('#4a3226'))
    for i in range(win):
        wx = x0 + 5 + i * 11 if win else 0
        if door and abs(wx + 3 - dx) < 8: wx = dx + 9
        if wx + 7 > x1 - 1: continue
        wy = gy - 13
        q = cv.rect(wx, wy, wx + 7, wy + 8, fr, .4); cv.rect(wx + 1, wy + 1, wx + 6, wy + 7, gl, .8, part=q)
        cv.rect(wx + 3, wy + 1, wx + 4, wy + 7, fr, .4, part=q); cv.rect(wx + 1, wy + 3.5, wx + 6, wy + 4.5, fr, .4, part=q)
        sh_ = cv.m(roof)                                                                                   # shutters in the roof's colour, and a box of flowers under the sill
        for sx_ in (wx - 2, wx + 7): t_ = cv.rect(sx_, wy, sx_ + 2, wy + 8, sh_, .6); cv.relit((cv.part == t_) & ((cv.Y % 3) < 1), -.2)
        bx = cv.rect(wx - 1, wy + 8, wx + 8, wy + 10.5, beam, .6)
        for k, c_ in enumerate(('#e85a6a', '#ffd75e', '#f6f0e0', '#e85a6a')): cv.px(wx + k * 2 + (seed + i) % 2, wy + 7.5, rgb(c_)); cv.px(wx + 1 + k * 2, wy + 8.5, rgb('#4f9a44'))
    if sign:
        sx, sy = x0 + 3, ry + 3
        b = cv.rect(sx, sy, sx + 11, sy + 9, fr, .45); cv.rect(sx + 1, sy + 1, sx + 10, sy + 8, cv.m('#f0e2c0'), .8, part=b)
        for (px_, py_, col) in sign: cv.px(sx + 1 + px_, sy + 1 + py_, rgb(col))
    if banner:
        bm = cv.m(banner); px_ = (x0 + x1) / 2
        p = cv.rect(px_ - .8, top - 9, px_ + .8, top + 2, fr, .5); cv.poly([(px_ + .8, top - 9), (px_ + 9, top - 7.5), (px_ + .8, top - 4)], bm, grad=(.85, .5), part=p)
    return cv

def icon_pts(kind):
    P = {'card': [(2, 1, '#3a2a5a'), (3, 1, '#3a2a5a'), (4, 1, '#3a2a5a'), (5, 1, '#3a2a5a'), (6, 1, '#3a2a5a'), (2, 2, '#3a2a5a'), (6, 2, '#3a2a5a'), (2, 3, '#3a2a5a'), (6, 3, '#3a2a5a'), (2, 4, '#3a2a5a'), (6, 4, '#3a2a5a'), (2, 5, '#3a2a5a'), (3, 5, '#3a2a5a'), (4, 5, '#3a2a5a'), (5, 5, '#3a2a5a'), (6, 5, '#3a2a5a'), (4, 3, '#e8b230'), (3, 3, '#e8b230'), (5, 3, '#e8b230')],
         'coin': [(3, 1, '#e8b230'), (4, 1, '#e8b230'), (5, 1, '#e8b230'), (2, 2, '#e8b230'), (6, 2, '#e8b230'), (2, 3, '#e8b230'), (6, 3, '#e8b230'), (2, 4, '#e8b230'), (6, 4, '#e8b230'), (3, 5, '#e8b230'), (4, 5, '#e8b230'), (5, 5, '#e8b230'), (4, 3, '#b07a18')],
         'heart': [(2, 1, '#c0392b'), (3, 1, '#c0392b'), (5, 1, '#c0392b'), (6, 1, '#c0392b'), (1, 2, '#c0392b'), (2, 2, '#c0392b'), (3, 2, '#c0392b'), (4, 2, '#c0392b'), (5, 2, '#c0392b'), (6, 2, '#c0392b'), (7, 2, '#c0392b'), (2, 3, '#c0392b'), (3, 3, '#c0392b'), (4, 3, '#c0392b'), (5, 3, '#c0392b'), (6, 3, '#c0392b'), (3, 4, '#c0392b'), (4, 4, '#c0392b'), (5, 4, '#c0392b'), (4, 5, '#c0392b')],
         'paw': [(2, 1, '#5a4030'), (4, 0, '#5a4030'), (6, 1, '#5a4030'), (3, 3, '#5a4030'), (4, 3, '#5a4030'), (5, 3, '#5a4030'), (3, 4, '#5a4030'), (4, 4, '#5a4030'), (5, 4, '#5a4030'), (4, 5, '#5a4030')],
         'hammer': [(2, 1, '#6a6a72'), (3, 1, '#6a6a72'), (4, 1, '#6a6a72'), (5, 1, '#6a6a72'), (2, 2, '#6a6a72'), (3, 2, '#6a6a72'), (4, 2, '#6a6a72'), (5, 2, '#6a6a72'), (4, 3, '#7a5636'), (4, 4, '#7a5636'), (4, 5, '#7a5636'), (4, 6, '#7a5636')],
         'wagon': [(1, 2, '#7a5636'), (2, 2, '#7a5636'), (3, 2, '#7a5636'), (4, 2, '#7a5636'), (5, 2, '#7a5636'), (6, 2, '#7a5636'), (7, 2, '#7a5636'), (1, 3, '#7a5636'), (7, 3, '#7a5636'), (2, 4, '#3a2a22'), (3, 5, '#3a2a22'), (6, 4, '#3a2a22'), (5, 5, '#3a2a22'), (2, 5, '#3a2a22'), (6, 5, '#3a2a22')]}
    X = '#3a2a22'
    P['mug'] = [(2, 1, '#e8b230'), (3, 1, '#fff6d8'), (4, 1, '#fff6d8'), (5, 1, '#e8b230'), (2, 2, '#e8b230'), (3, 2, '#e8b230'), (4, 2, '#e8b230'), (5, 2, '#e8b230'), (6, 2, X), (2, 3, '#e8b230'), (3, 3, '#e8b230'), (4, 3, '#e8b230'), (5, 3, '#e8b230'), (7, 3, X), (2, 4, '#e8b230'), (3, 4, '#e8b230'), (4, 4, '#e8b230'), (5, 4, '#e8b230'), (6, 4, X), (2, 5, '#b07a18'), (3, 5, '#b07a18'), (4, 5, '#b07a18'), (5, 5, '#b07a18')]
    P['bread'] = [(2, 3, '#d89a50'), (3, 2, '#d89a50'), (4, 2, '#e8b870'), (5, 2, '#d89a50'), (6, 3, '#d89a50'), (2, 4, '#b07a38'), (3, 3, '#e8b870'), (4, 3, '#d89a50'), (5, 3, '#e8b870'), (6, 4, '#b07a38'), (3, 4, '#d89a50'), (4, 4, '#d89a50'), (5, 4, '#d89a50')]
    P['potion'] = [(4, 0, '#a8824e'), (4, 1, '#c8e0f0'), (3, 2, '#c8e0f0'), (5, 2, '#c8e0f0'), (2, 3, '#e04848'), (3, 3, '#e04848'), (4, 3, '#ff8a7a'), (5, 3, '#e04848'), (6, 3, '#e04848'), (2, 4, '#e04848'), (3, 4, '#e04848'), (4, 4, '#e04848'), (5, 4, '#e04848'), (6, 4, '#e04848'), (3, 5, '#c0392b'), (4, 5, '#c0392b'), (5, 5, '#c0392b')]
    P['book'] = [(2, 1, '#8a2a3a'), (3, 1, '#8a2a3a'), (4, 1, '#8a2a3a'), (5, 1, '#8a2a3a'), (6, 1, '#f6f0e0'), (2, 2, '#8a2a3a'), (3, 2, '#e8b230'), (4, 2, '#e8b230'), (5, 2, '#8a2a3a'), (6, 2, '#f6f0e0'), (2, 3, '#8a2a3a'), (3, 3, '#8a2a3a'), (4, 3, '#8a2a3a'), (5, 3, '#8a2a3a'), (6, 3, '#f6f0e0'), (2, 4, '#8a2a3a'), (3, 4, '#8a2a3a'), (4, 4, '#8a2a3a'), (5, 4, '#8a2a3a'), (6, 4, '#f6f0e0'), (2, 5, '#6a1a2a'), (3, 5, '#6a1a2a'), (4, 5, '#6a1a2a'), (5, 5, '#6a1a2a')]
    P['shield'] = [(2, 1, '#2f7a78'), (3, 1, '#2f7a78'), (4, 1, '#e8b230'), (5, 1, '#2f7a78'), (6, 1, '#2f7a78'), (2, 2, '#2f7a78'), (3, 2, '#2f7a78'), (4, 2, '#e8b230'), (5, 2, '#2f7a78'), (6, 2, '#2f7a78'), (2, 3, '#e8b230'), (3, 3, '#e8b230'), (4, 3, '#e8b230'), (5, 3, '#e8b230'), (6, 3, '#e8b230'), (3, 4, '#2f7a78'), (4, 4, '#e8b230'), (5, 4, '#2f7a78'), (4, 5, '#2f7a78')]
    P['frame'] = [(1, 1, '#e8b230'), (2, 1, '#e8b230'), (3, 1, '#e8b230'), (4, 1, '#e8b230'), (5, 1, '#e8b230'), (6, 1, '#e8b230'), (7, 1, '#e8b230'), (1, 2, '#e8b230'), (7, 2, '#e8b230'), (1, 3, '#e8b230'), (7, 3, '#e8b230'), (1, 4, '#e8b230'), (7, 4, '#e8b230'), (1, 5, '#e8b230'), (2, 5, '#e8b230'), (3, 5, '#e8b230'), (4, 5, '#e8b230'), (5, 5, '#e8b230'), (6, 5, '#e8b230'), (7, 5, '#e8b230'), (3, 3, '#5a8ae8'), (4, 3, '#9a5ae0'), (5, 3, '#5a8ae8'), (3, 2, '#6ac86a'), (4, 2, '#5a8ae8'), (5, 2, '#6ac86a'), (3, 4, '#9a5ae0'), (4, 4, '#6ac86a'), (5, 4, '#9a5ae0')]
    return P[kind]

B = {}
def reg(name, cv, tw, th, extra=None):
    if extra: extra(cv)
    B[name] = dict(img=cv.render(), tw=tw, th=th)

ROOFS = dict(meadow='#b0503a', forest='#4a6a48', desert='#c88a48', tundra='#5a7a9a', swamp='#6a5a7a', volcanic='#5a3a3e', crystal='#8a5ab0', coast='#3a8a9a', autumn='#c86a2a', fungal='#3a9a9a', steppe='#a89a4a', barrens='#8a4a3a')
def hall_extra(cv):
    w, h = cv.w, cv.h; st = cv.m('#9a9aa2'); gd = cv.m('#e8b230')
    for x in (10, w - 12): cv.rect(x, h - 22, x + 3, h - 2.5, st, .7)
    cv.ell(w / 2 + 12.8, h - 26, 3.2, 3.2, gd)
reg('town_hall', house(84, 78, '#3a6a9a', 'plaster', .5, True, 4, True, banner='#c0392b', wide_door=True, door_x=54.5), 5, 3, hall_extra)
reg('cottage', house(48, 46, '#b0503a', 'plaster', .5, True, 1, True), 3, 2)
reg('storehouse', house(52, 50, '#7a5a3a', 'wood', .52, True, 0, False, wide_door=True, door_x=26, sign=icon_pts('hammer')), 3, 2)
def press_extra(cv):
    w, h = cv.w, cv.h; ir = cv.m('#6a6a72'); wd = cv.m('#5a4030')
    p = cv.rect(w - 15, h - 20, w - 5, h - 2.5, wd, .55); cv.rect(w - 14, h - 13, w - 6, h - 10, ir, .8, part=p); cv.rect(w - 11, h - 26, w - 9, h - 13, ir, .7, part=p); cv.rect(w - 15, h - 27, w - 5, h - 25, ir, .85, part=p)
reg('card_press', house(60, 54, '#5a3a8a', 'stone', .5, True, 1, True, sign=icon_pts('card'), door_x=24), 4, 2, press_extra)
def mill_extra(cv):
    w, h = cv.w, cv.h; wd = cv.m('#7a5636'); cx, cy, r = w - 13, h - 17, 11
    p = cv.ell(cx, cy, r, r, wd, flat=.55); cv.mat[(cv.part == p) & (((cv.X - cx) ** 2 + (cv.Y - cy) ** 2) < (r - 2.5) ** 2)] = -1
    for a in range(8):
        an = a * math.pi / 4; cv.cap(cx, cy, cx + math.cos(an) * (r - 1), cy + math.sin(an) * (r - 1), .9, .9, wd, flat=.7 if a % 2 else .45, part=p)
    cv.ell(cx, cy, 2.2, 2.2, cv.m('#6a6a72'), part=p)
reg('paper_mill', house(64, 54, '#c8a050', 'plaster', .5, True, 1, False, door_x=20), 4, 2, mill_extra)
def vat_extra(cv):
    w, h = cv.w, cv.h; wd = cv.m('#7a5636'); ink = cv.m('#3a2a6a'); ink2 = cv.m('#8a2a4a'); hoop = cv.m('#6a6a72')
    for (x, c) in ((11, ink), (27, ink2)):
        p = cv.cap(x, h - 5, x, h - 14, 7, 7.5, wd); cv.mat[(cv.part == p) & (cv.Y < h - 14)] = -1; cv.mat[(cv.part == p) & (cv.Y > h - 3)] = -1
        cv.ell(x, h - 14, 7.5, 3, wd, flat=.4, part=p); cv.ell(x, h - 14, 6, 2.1, c, flat=.6, part=p); cv.relit((cv.part == p) & (abs(cv.Y - (h - 9)) < .6) & (cv.mat == wd), -.3)
def open_shed(w, h, roof, post='#7a5636'):
    cv = Cv(w, h); pm = cv.m(post); rf = cv.m(roof); gy = h - 2.5
    for x in (5, w - 7): cv.rect(x, 12, x + 2.5, gy, pm, .6)
    rp = cv.poly([(1.5, 15), (5, 3.5), (w - 5, 3.5), (w - 1.5, 15)], rf, grad=(.85, .45)); cv.relit((cv.part == rp) & (((cv.Y - 3) % 4) < 1), -.2); cv.lit[(cv.part == rp) & (cv.Y < 5)] = .97
    return cv
c = open_shed(40, 44, '#6a4a8a'); vat_extra(c); reg('ink_vat', c, 2, 2)
def lumber_extra(cv):
    w, h = cv.w, cv.h; lg = cv.m('#a8824e'); en = cv.m('#e0c090')
    for i, (x, y) in enumerate(((12, h - 5), (20, h - 5), (28, h - 5), (16, h - 10), (24, h - 10), (20, h - 15))):
        p = cv.ell(x, y, 4, 3.3, lg); cv.ell(x, y, 2.6, 2.0, en, flat=.7, part=p); cv.px(x, y, rgb('#a8824e'))
    ax = cv.m('#9a9aa2'); q = cv.cap(40, h - 4, 46, h - 16, .9, .9, cv.m('#5a4030')); cv.poly([(44, h - 18), (50, h - 17), (49, h - 12), (45, h - 13)], ax, grad=(.9, .5), part=q)
c = open_shed(56, 44, '#4a6a48'); lumber_extra(c); reg('lumber_camp', c, 3, 2)
def quarry_extra(cv):
    w, h = cv.w, cv.h; st = cv.m('#8a8a92'); wd = cv.m('#5a4030')
    for (x, y, rx, ry) in ((12, h - 7, 8, 6), (26, h - 6, 7, 5), (19, h - 13, 7, 5.5), (38, h - 5, 5, 4)):
        pts = [(x + math.cos(i * math.pi * 2 / 7 + .5) * rx, y + math.sin(i * math.pi * 2 / 7 + .5) * ry) for i in range(7)]
        p = cv.poly(pts, st, grad=(.86, .38)); cv.lit[(cv.part == p) & (cv.X < x - rx * .3)] += .12; cv.mat[(cv.part == p) & (cv.Y > h - 2.5)] = -1
    q = cv.cap(44, h - 3, 48, h - 15, .9, .9, wd); cv.poly([(42, h - 17), (48, h - 18.5), (54, h - 16), (48, h - 15)], cv.m('#6a6a72'), grad=(.9, .5), part=q)
c = open_shed(58, 44, '#8a8a92'); quarry_extra(c); reg('quarry', c, 3, 2)
def farm():
    cv = Cv(64, 50); so = cv.m('#6e4c34'); gr = cv.m('#5aa048'); wh = cv.m('#e8c860'); wd = cv.m('#a8824e'); gy = 47.5
    p = cv.rect(3, 10, 61, gy, so, .5); cv.relit((cv.part == p) & ((cv.Y % 6) < 2), -.2)
    for r in range(6):
        for i in range(9):
            x, y = 7 + i * 6 + (r % 2) * 2, 15 + r * 6
            cv.cap(x, y, x, y - 4, .8, .6, gr, part=p); cv.px(x, y - 5, cv.ramps[wh][3]); cv.px(x, y - 6, cv.ramps[wh][2])
    for x in range(3, 62, 8):
        cv.rect(x, 5, x + 2, 12, wd, .6, part=p)
    cv.rect(3, 7, 61, 8.5, wd, .75, part=p)
    sc = cv.cap(52, 30, 52, 12, 1, 1, wd, part=p); cv.cap(46, 17, 58, 17, 1, 1, wd, part=p); cv.ell(52, 12, 3.2, 3, cv.m('#e0c070'), part=p); cv.ell(52, 9.2, 5, 1.4, cv.m('#a8824e'), part=p)
    return cv
reg('farm', farm(), 4, 3)
def fence_pen(w, h, heart=False):
    cv = Cv(w, h); wd = cv.m('#a8824e'); gy = h - 2.5; hay = cv.m('#e0c070')
    p = None
    for x in range(3, w - 3, 9): p = cv.rect(x, 4, x + 2.5, 13, wd, .55, part=p)
    cv.rect(3, 6, w - 3.5, 7.5, wd, .78, part=p); cv.rect(3, 10, w - 3.5, 11.5, wd, .6, part=p)
    for y in range(10, int(gy) - 6, 9):
        cv.rect(3, y, 5.5, y + 9, wd, .6, part=p); cv.rect(w - 6, y, w - 3.5, y + 9, wd, .6, part=p)
    for x in range(3, w - 3, 9):
        if abs(x - w / 2) > 7: cv.rect(x, gy - 9, x + 2.5, gy, wd, .62, part=p)
    cv.rect(3, gy - 7, w / 2 - 7, gy - 5.5, wd, .82, part=p); cv.rect(w / 2 + 7, gy - 7, w - 3.5, gy - 5.5, wd, .82, part=p)
    cv.rect(3, gy - 3.5, w / 2 - 7, gy - 2, wd, .62, part=p); cv.rect(w / 2 + 7, gy - 3.5, w - 3.5, gy - 2, wd, .62, part=p)
    cv.rect(w / 2 - 7, gy - 9, w / 2 - 4.5, gy, wd, .62, part=p); cv.rect(w / 2 + 4.5, gy - 9, w / 2 + 7, gy, wd, .62, part=p)
    cv.ell(13, 17, 6, 3.2, hay, part=p); cv.rect(3, 13, 6, gy - 8, wd, .6, part=p); cv.rect(w - 6, 13, w - 3.5, gy - 8, wd, .6, part=p)
    if heart:
        for (px_, py_, col) in icon_pts('heart'): cv.px(w / 2 - 4 + px_, gy - 14 + py_, rgb(col))
        cv.rect(w / 2 - .8, gy - 8, w / 2 + .8, gy - 4, wd, .5, part=p)
    return cv
reg('ranch', fence_pen(72, 56), 4, 3); reg('breeding_pen', fence_pen(56, 50, True), 3, 3)
def stall_extra(cv):
    w, h = cv.w, cv.h; wd = cv.m('#a8824e'); gy = h - 2.5
    p = cv.rect(4, gy - 12, w - 4, gy, wd, .6); cv.rect(3, gy - 14, w - 3, gy - 11, wd, .85, part=p)
    for i, col in enumerate(('#e8b230', '#5a8ae8', '#9a5ae0', '#6ac86a', '#e85a6a')):
        x = 8 + i * 8; q = cv.rect(x, gy - 21, x + 6, gy - 13, cv.m('#f6f0e0'), .85); cv.rect(x + 1, gy - 20, x + 5, gy - 16, cv.m(col), .7, part=q)
def stall(roof):
    cv = Cv(56, 46); pm = cv.m('#7a5636'); a = cv.m(roof); b = cv.m('#f0e8d8'); gy = 43.5
    for x in (4, 49): cv.rect(x, 12, x + 2.5, gy, pm, .6)
    rp = cv.poly([(1.5, 16), (5, 3.5), (51, 3.5), (54.5, 16)], a, grad=(.88, .5)); cv.repaint((cv.part == rp) & (((cv.X + 2) % 12) < 6), b)
    for x in range(2, 54, 6): cv.ell(x + 3, 16, 3, 2, a if (x // 6) % 2 else b, part=rp)
    stall_extra(cv); return cv
reg('market_stall', stall('#c0392b'), 3, 2)
def caravan():
    cv = Cv(64, 46); wd = cv.m('#8a6238'); cl = cv.m('#f0e8d8'); wh = cv.m('#5a4030'); ir = cv.m('#6a6a72'); gy = 43.5
    p = cv.rect(8, gy - 16, 46, gy - 7, wd, .62); cv.relit((cv.part == p) & ((cv.X % 5) < 1), -.2)
    q = cv.ell(27, gy - 17, 19, 13, cl); cv.mat[(cv.part == q) & (cv.Y > gy - 15.5)] = -1; cv.relit((cv.part == q) & ((cv.X % 9) < 1), -.22)
    for x in (16, 39):
        r = cv.ell(x, gy - 5, 5.6, 5.6, wh, flat=.5); cv.mat[(cv.part == r) & (((cv.X - x) ** 2 + (cv.Y - gy + 5) ** 2) < 12)] = -1
        cv.cap(x - 4.5, gy - 5, x + 4.5, gy - 5, .7, .7, wh, flat=.6, part=r); cv.cap(x, gy - 9.5, x, gy - .5, .7, .7, wh, flat=.6, part=r); cv.ell(x, gy - 5, 1.5, 1.5, ir, part=r)
    cv.cap(46, gy - 9, 56, gy - 6, 1, 1, wd, part=p)
    s = cv.rect(57.5, gy - 22, 59.5, gy, wh, .55); cv.poly([(50, gy - 21), (61, gy - 21), (63, gy - 18.5), (61, gy - 16), (50, gy - 16)], wd, grad=(.85, .55), part=s)
    return cv
reg('caravan_post', caravan(), 4, 2)
reg('trapper_hut', house(40, 42, '#6a5a3a', 'wood', .5, True, 0, False, door_x=20, sign=icon_pts('paw')), 2, 2)
def forge_extra(cv):
    w, h = cv.w, cv.h; ir = cv.m('#4a4a52'); gl = cv.m('#ff8a2a')
    p = cv.poly([(w - 17, h - 9), (w - 5, h - 9), (w - 7, h - 6.5), (w - 9, h - 6.5), (w - 8.5, h - 3), (w - 13.5, h - 3), (w - 13, h - 6.5), (w - 15, h - 6.5)], ir, grad=(.9, .4))
    cv.px(8, 8, rgb('#ffb030'), True)
c = house(56, 50, '#4a4a52', 'stone', .5, True, 1, True, door_x=20, sign=icon_pts('hammer')); reg('forge', c, 3, 2, forge_extra)
reg('townhouse', house(56, 58, '#8a3a4a', 'plaster', .44, True, 3, True, door_x=40), 3, 2)
reg('tavern', house(72, 60, '#8a3a2a', 'plaster', .48, True, 3, True, sign=icon_pts('mug'), door_x=50, wide_door=True), 4, 2)
reg('kitchen', house(48, 46, '#c8a050', 'plaster', .5, True, 1, True, sign=icon_pts('bread'), door_x=30), 3, 2)
reg('workshop', house(56, 50, '#5a6a3a', 'wood', .5, True, 1, False, sign=icon_pts('hammer'), door_x=36), 3, 2)
reg('alchemist', house(48, 52, '#6a3a8a', 'stone', .46, True, 1, True, sign=icon_pts('potion'), door_x=30), 3, 2)
reg('library', house(64, 60, '#2f5a8a', 'stone', .46, True, 3, False, sign=icon_pts('book'), door_x=44), 4, 2, hall_extra)
reg('guild_hall', house(76, 66, '#3a6a48', 'plaster', .48, True, 3, True, sign=icon_pts('shield'), door_x=52, wide_door=True), 4, 3)
reg('museum', house(76, 62, '#d8d0c0', 'stone', .44, True, 2, False, sign=icon_pts('frame'), door_x=38, wide_door=True), 4, 3, hall_extra)
def stable_extra(cv):
    w, h = cv.w, cv.h; hay = cv.m('#e0c070'); wd = cv.m('#7a5636')
    cv.ell(14, h - 7, 8, 4.5, hay); cv.rect(26, h - 14, 28.5, h - 2.5, wd, .6); cv.rect(40, h - 14, 42.5, h - 2.5, wd, .6); cv.rect(26, h - 12, 58, h - 10.5, wd, .8); cv.rect(26, h - 7, 58, h - 5.5, wd, .65)
c = open_shed(64, 48, '#8a5a3a'); stable_extra(c); reg('stable', c, 4, 2)
def blimp_parts(cv, cx, cy, sc=1.0):
    """An airship: striped hull, tail fins, a gondola slung under it on four lines."""
    hull = cv.m('#f0e2c0'); stripe = cv.m('#c0392b'); wood = cv.m('#8a6238'); rope = cv.m('#5a4030'); glass = cv.m('#8ad8f0'); brass = cv.m('#e8b230')
    h = cv.ell(cx, cy, 25 * sc, 9.5 * sc, hull, belly=.15)
    cv.repaint((cv.part == h) & (np.abs(cv.Y - cy) < 2.2 * sc), stripe)
    cv.repaint((cv.part == h) & (((cv.X - cx + 60) % (12 * sc)) < 1.0) & (np.abs(cv.Y - cy) >= 2.2 * sc), cv.m('#d8c8a0'))
    cv.poly([(cx - 22 * sc, cy - 2), (cx - 31 * sc, cy - 9 * sc), (cx - 27 * sc, cy), (cx - 31 * sc, cy + 9 * sc), (cx - 22 * sc, cy + 2)], stripe, grad=(.9, .55), part=h)
    cv.ell(cx + 24.5 * sc, cy, 2.2 * sc, 2.2 * sc, brass, part=h)
    gy = cy + 15 * sc
    for dx in (-9, -3, 3, 9): cv.cap(cx + dx * sc, cy + 7 * sc, cx + dx * .8 * sc, gy - 2, .6, .6, rope, part=h)
    g = cv.rect(cx - 10 * sc, gy - 3 * sc, cx + 10 * sc, gy + 3 * sc, wood, .62, part=h)
    for dx in (-6, 0, 6): cv.rect(cx + dx * sc - 1.6, gy - 1.8 * sc, cx + dx * sc + 1.6, gy + .6 * sc, glass, .8, part=h)
    return h

def blimp_dock():
    cv = Cv(84, 80); wood = cv.m('#8a6238'); dark = cv.m('#5a4030'); rope = cv.m('#5a4030'); lamp = cv.m('#ffd884'); gy = 77.5
    p = cv.rect(6, gy - 7, 60, gy, wood, .62); cv.relit((cv.part == p) & ((cv.X % 6) < 1), -.2)                  # the landing stage
    for x in (8, 30, 55): cv.rect(x, gy - 7, x + 2.5, gy, dark, .5, part=p)
    cv.rect(20, gy - 12, 23, gy - 7, dark, .6, part=p); cv.rect(44, gy - 12, 47, gy - 7, dark, .6, part=p); cv.rect(20, gy - 12.5, 47, gy - 11, wood, .8, part=p)   # rail
    m = cv.rect(68, 18, 72, gy, dark, .6, part=p)                                                                # the mooring mast
    cv.poly([(62, gy), (70, gy - 22), (78, gy)], dark, grad=(.8, .5), part=p); cv.rect(66, 30, 74, 32, wood, .8, part=p); cv.rect(66, 46, 74, 48, wood, .8, part=p)
    cv.ell(70, 15.5, 3, 3, lamp, part=p)
    h = blimp_parts(cv, 34, 22)
    cv.cap(59, 22, 68, 20, .6, .6, rope, part=p)                                                                 # nose line to the mast
    cv.cap(26, 40, 22, gy - 12, .6, .6, rope, part=p); cv.cap(42, 40, 46, gy - 12, .6, .6, rope, part=p)         # the boarding ladder lines
    return cv
reg('blimp_dock', blimp_dock(), 4, 2)

def arena():
    cv = Cv(132, 92); st = cv.m('#b8b0a0'); dk = cv.m('#7a7468'); sh = cv.m('#3a3430'); red = cv.m('#c0392b'); gold = cv.m('#e8b230'); gy = 89.5
    w = cv.rect(6, 30, 126, gy, st, .66)
    cv.relit((cv.part == w) & ((cv.Y % 9) < 1), -.16); cv.relit((cv.part == w) & (cv.Y < 34), .18)
    for i in range(7):                                                                                           # the upper arcade
        x = 15 + i * 17
        if i == 3: continue
        a = cv.rect(x - 4, 42, x + 4, 56, sh, .5, part=w); cv.ell(x, 42, 4, 4, sh, part=w)
    for x in (6, 40, 86, 120): cv.rect(x, 24, x + 6, gy, dk, .62, part=w)                                        # buttresses
    cv.rect(2, 26, 130, 31, dk, .8, part=w)
    for x in range(4, 128, 8): cv.rect(x, 21, x + 4, 26, st, .7, part=w)                                         # crenels
    g = cv.rect(54, 52, 78, gy, sh, .5, part=w); cv.ell(66, 52, 12, 11, sh, part=w)                              # the gate
    cv.rect(50, 48, 54, gy, dk, .7, part=w); cv.rect(78, 48, 82, gy, dk, .7, part=w)
    for x in (58, 66, 74): cv.rect(x - .7, 46, x + .7, gy, dk, .8, part=w)
    for x, c in ((26, red), (106, red)):                                                                         # banners
        cv.rect(x - .8, 4, x + .8, 26, dk, .6, part=w); cv.poly([(x + .8, 5), (x + 15, 8), (x + .8, 15)], c, grad=(.9, .6), part=w)
    cv.poly([(60, 34), (72, 34), (70, 44), (66, 47), (62, 44)], gold, grad=(.95, .6), part=w)                    # the champion's shield over the gate
    return cv
reg('arena', arena(), 8, 3)
for b_, col in ROOFS.items():
    reg(f'npc_house_{b_}', house(48, 46, col, 'plaster' if b_ in ('meadow', 'forest', 'coast', 'swamp') else ('stone' if b_ in ('tundra', 'crystal') else 'dark' if b_ == 'volcanic' else 'wood'), .5, True, 1, True, seed=3), 3, 2)
    reg(f'npc_hall_{b_}', house(72, 66, col, 'stone' if b_ not in ('meadow', 'desert') else 'plaster', .5, True, 3, True, banner='#e8b230', wide_door=True, door_x=46.5), 4, 3)
    reg(f'npc_stall_{b_}', stall(col), 3, 2)


# ============================================================ v9: the shop
# Everything the player used to build as a house now stands inside the shop as a fixture. The old houses stay on as the city.
for n_ in ('library', 'cottage', 'guild_hall', 'townhouse', 'tavern', 'workshop', 'museum', 'forge', 'kitchen', 'alchemist', 'storehouse', 'card_press'):
    B['city_' + n_] = B[n_]

# ---- v15: a town of streets. A house fronts its street, so not every one is seen head-on:
#   house()                 the door faces us (it stands on the far side of a street that runs across the screen)
#   house(door=False)       its back is to us (it stands on the near side; the door is round the other side)
#   house_gable(side=...)   it stands end-on beside a street that runs up the screen: we see the gable wall and both slopes of the roof
#                           running away from us, and the door is in the left or right wall, marked by a porch, a step and a hanging sign.
def house_gable(roof='#b0503a', wall='plaster', side='r', sign=None, seed=0, deep=30, chimney=True):
    w, h = 46, 34 + deep; cv = Cv(w, h); gy = h - 2.5
    wm = cv.m({'plaster': '#e8dcc0', 'wood': '#a8824e', 'stone': '#9a9aa2', 'dark': '#6a5a52'}[wall])
    beam = cv.m('#5a4030'); stone = cv.m('#8a8a92'); rf = cv.m(roof); gl = cv.m('#ffd884'); fr = cv.m('#4a3226'); dr = cv.m('#7a5636')
    x0 = 3.5 if side == 'r' else 10.5; x1 = x0 + 32; xm = (x0 + x1) / 2; ey = gy - 17; py = gy - 29      # eaves, peak
    # the roof, seen from its end and from above: two slopes running away up the screen, the left one in the light
    L = cv.poly([(x0 - 2.5, ey + 1), (xm, py), (xm, py - deep), (x0 - 2.5, ey + 1 - deep)], rf, grad=(.9, .7))
    R = cv.poly([(xm, py), (x1 + 2.5, ey + 1), (x1 + 2.5, ey + 1 - deep), (xm, py - deep)], rf, grad=(.6, .46))
    for prt in (L, R):
        sel = cv.part == prt
        cv.relit(sel & (((cv.Y + (0 if prt == L else 2)) % 5) < 1), -.14)                                   # courses of shingle, stepping away
        cv.relit(sel & ((((cv.Y // 5) % 2) * 2 + cv.X) % 5 < 1) & ((cv.Y % 5) >= 1), -.07)
    cv.rect(xm - 1, py - deep, xm + 1, py + 1, rf, .98)                                                      # the ridge
    cv.rect(x0 - 2.5, ey - deep, x1 + 2.5, ey + 2 - deep, rf, .4)                                            # the far eave
    if chimney:
        cx_ = xm + (8 if side == 'r' else -12); c = cv.rect(cx_, py - deep + 6, cx_ + 5, py - deep + 15, stone, .6); cv.rect(cx_ - 1, py - deep + 5, cx_ + 6, py - deep + 7, stone, .85, part=c)
    # the gable wall
    wl = cv.rect(x0, ey, x1, gy, wm, .66); cv.poly([(x0, ey + .5), (xm, py + 1.5), (x1, ey + .5)], wm, .7, part=wl)
    cv.rect(x0, gy - 3, x1, gy, stone, .5, part=wl)
    cv.relit((cv.part == wl) & (cv.mat == stone) & (((cv.X + (cv.Y.astype(int) % 2) * 3) % 6) < 1), -.2)
    if wall == 'plaster':
        for x in (x0, x1 - 2, xm - 1): cv.rect(x, ey, x + 2, gy - 3, beam, .5, part=wl)
        cv.rect(x0, ey - .5, x1, ey + 1, beam, .5, part=wl)
    elif wall == 'wood': cv.relit((cv.part == wl) & (cv.mat == wm) & ((cv.Y % 4) < 1), -.2)
    else:
        cv.relit((cv.part == wl) & (cv.mat == wm) & ((cv.Y % 4) < 1), -.18); cv.relit((cv.part == wl) & (cv.mat == wm) & (((cv.X + (cv.Y // 4 % 2) * 4) % 8) < 1), -.18)
    # barge boards along the gable, under the roof's edge
    for (ax, ay, bx, by) in ((x0 - 2.5, ey + 1, xm, py), (xm, py, x1 + 2.5, ey + 1)):
        cv.poly([(ax, ay), (bx, by), (bx, by + 2.2), (ax, ay + 2.2)], rf, .36)
    q = cv.rect(xm - 2.5, py + 6, xm + 2.5, py + 11, fr, .4); cv.rect(xm - 1.5, py + 7, xm + 1.5, py + 10, gl, .8, part=q)      # the attic window
    for wx in (x0 + 5, x1 - 12):
        wy = gy - 13; q = cv.rect(wx, wy, wx + 7, wy + 8, fr, .4); cv.rect(wx + 1, wy + 1, wx + 6, wy + 7, gl, .8, part=q)
        cv.rect(wx + 3, wy + 1, wx + 4, wy + 7, fr, .4, part=q); cv.rect(wx + 1, wy + 3.5, wx + 6, wy + 4.5, fr, .4, part=q)
        bx_ = cv.rect(wx - 1, wy + 8, wx + 8, wy + 10.5, beam, .6)
        for k, c_ in enumerate(('#e85a6a', '#ffd75e', '#f6f0e0', '#e85a6a')): cv.px(wx + k * 2 + seed % 2, wy + 7.5, rgb(c_)); cv.px(wx + 1 + k * 2, wy + 8.5, rgb('#4f9a44'))
    # the way in, round the side: a porch roof, the edge of the open door, a step, and a sign hung out over the street
    d = 1 if side == 'r' else -1; ex = x1 if side == 'r' else x0
    cv.rect(min(ex, ex + d * 1.6), gy - 12, max(ex, ex + d * 1.6), gy, fr, .35)
    cv.poly([(ex, gy - 15), (ex + d * 7, gy - 12.5), (ex + d * 7, gy - 10), (ex, gy - 12.5)], rf, .5)
    cv.rect(min(ex + d * .5, ex + d * 6.5), gy - 1.5, max(ex + d * .5, ex + d * 6.5), gy + 1.2, stone, .8)
    cv.rect(min(ex, ex + d * 9), gy - 24, max(ex, ex + d * 9), gy - 23, fr, .5)                              # the bracket
    sx0 = ex + (1.5 if side == 'r' else -9.5)
    if sign:
        b = cv.rect(sx0, gy - 23, sx0 + 9, gy - 14.5, fr, .45); cv.rect(sx0 + 1, gy - 22, sx0 + 8, gy - 15.5, cv.m('#f0e2c0'), .8, part=b)
        for (px_, py_, col) in sign:
            if px_ < 7 and py_ < 7: cv.px(sx0 + 1 + px_, gy - 22 + py_, rgb(col))
    else:
        cv.rect(sx0 + 3, gy - 23, sx0 + 5.5, gy - 19, fr, .5); cv.px(sx0 + 4, gy - 21.5, rgb('#ffe9a8'), True)   # no trade: a lantern hangs there instead
    return cv

ROW = [('#b0503a', 'plaster'), ('#4a6a48', 'plaster'), ('#c88a48', 'wood'), ('#5a7a9a', 'stone'), ('#8a3a4a', 'plaster'), ('#6a5a7a', 'plaster'), ('#3a8a9a', 'plaster'), ('#c86a2a', 'wood'), ('#7a5a3a', 'wood'), ('#a89a4a', 'plaster'), ('#5a6a3a', 'stone'), ('#8a5ab0', 'plaster')]
for i_, (col_, wall_) in enumerate(ROW):
    reg(f'row{i_}_f', house(48, 46 + (i_ % 3) * 4, col_, wall_, .5 - (i_ % 3) * .03, True, 1 + i_ % 2, i_ % 2 == 0, seed=i_), 3, 2)
    reg(f'row{i_}_b', house(48, 46 + (i_ % 3) * 4, col_, wall_, .5 - (i_ % 3) * .03, False, 1 + (i_ + 1) % 2, True, seed=i_ + 5), 3, 2)
    reg(f'row{i_}_l', house_gable(col_, wall_, 'l', None, i_, 30, i_ % 2 == 0), 2, 3)
    reg(f'row{i_}_r', house_gable(col_, wall_, 'r', None, i_, 30, i_ % 2 == 1), 2, 3)
for n_, col_, wall_, ic_ in (('tavern', '#8a3a2a', 'plaster', 'mug'), ('workshop', '#5a6a3a', 'wood', 'hammer'), ('alchemist', '#6a3a8a', 'stone', 'potion'), ('kitchen', '#c8a050', 'plaster', 'bread')):
    reg(f'city_{n_}_r', house_gable(col_, wall_, 'r', icon_pts(ic_), 1, 36), 2, 3)
    reg(f'city_{n_}_l', house_gable(col_, wall_, 'l', icon_pts(ic_), 1, 36), 2, 3)
reg('city_forge_l', house_gable('#4a4a52', 'stone', 'l', icon_pts('hammer'), 2, 36), 2, 3); reg('city_forge_r', house_gable('#4a4a52', 'stone', 'r', icon_pts('hammer'), 2, 36), 2, 3)

WOOD, DARKW, IRON, BRASS, PAPER, GLASS = '#a8824e', '#6a4a30', '#6a6a76', '#e8b230', '#f6f0e0', '#9ad4f0'
CARDS = ('#e8b230', '#5a8ae8', '#9a5ae0', '#6ac86a', '#e85a6a')
def table(cv, x0, x1, top, gy, col=WOOD, legs=True, skirt=False):
    wd = cv.m(col); p = cv.rect(x0, top, x1, top + 4, wd, .85)
    if skirt: cv.rect(x0 + 1, top + 4, x1 - 1, gy, wd, .52, part=p); cv.relit((cv.part == p) & (cv.Y > top + 4) & ((cv.X % 8) < 1), -.16)
    elif legs:
        for x in (x0 + 1, x1 - 4): cv.rect(x, top + 4, x + 3, gy, wd, .5, part=p)
        cv.rect(x0 + 1, top + 4, x1 - 1, top + 7, wd, .48, part=p)
    return p
def cardrow(cv, x, y, n, step=6, w=5, h=7):
    for i in range(n):
        q = cv.rect(x + i * step, y, x + i * step + w, y + h, cv.m(PAPER), .85); cv.rect(x + i * step + 1, y + 1, x + i * step + w - 1, y + h - 3, cv.m(CARDS[i % 5]), .7, part=q)
def shelf(cv, x0, x1, top, gy, rows, col=DARKW, fill=None, seed=0):
    import random; r = random.Random(seed)
    wd = cv.m(col); p = cv.rect(x0, top, x1, gy, wd, .5); cv.rect(x0, top, x1, top + 2, wd, .85, part=p)
    rh = (gy - top - 3) / rows
    for k in range(rows):
        y0 = top + 3 + k * rh; cv.rect(x0 + 2, y0, x1 - 2, y0 + rh - 2, wd, .28, part=p)
        x = x0 + 3
        while x < x1 - 5:
            w = r.choice((2, 3, 3, 4)); h = r.uniform(rh * .45, rh - 3)
            if fill == 'crates': w = r.choice((6, 7, 8)); h = rh - 4; c = r.choice(('#b89058', '#9a7444', '#c8a468'))
            else: c = r.choice(fill or ('#b8482a', '#3a6ad0', '#e8b230', '#5aa85a', '#a05ae0', '#d8d0c0'))
            if x + w > x1 - 2: break
            cv.rect(x, y0 + rh - 2 - h, x + w, y0 + rh - 2, cv.m(c), .7, part=p); x += w + (1 if fill == 'crates' else r.choice((0, 0, 1)))
    return p

def f_counter():
    cv = Cv(68, 38); gy = 35.5; p = table(cv, 2, 66, 17, gy, WOOD, skirt=True); cv.rect(2, 21, 66, 23, cv.m(DARKW), .5, part=p)
    q = cv.rect(8, 8, 20, 17, cv.m(BRASS), .7); cv.rect(9, 5, 19, 9, cv.m(BRASS), .9, part=q); cv.rect(10, 6, 18, 8, cv.m('#2a3a4a'), .6, part=q); cv.rect(7, 15, 21, 17, cv.m(BRASS), .5, part=q)
    for k in range(3): cv.px(11 + k * 3, 11, '#7a5a10'); cv.px(11 + k * 3, 13, '#7a5a10')
    cardrow(cv, 28, 10, 4); cv.ell(58, 13, 3.2, 3.2, cv.m(BRASS)); cv.rect(57, 15, 60, 17, cv.m(DARKW), .5)
    cv.rect(28, 26, 40, 32, cv.m('#c0392b'), .7, part=p); cv.rect(30, 28, 38, 30, cv.m(BRASS), .9, part=p)
    return cv
def f_case():
    cv = Cv(48, 32); gy = 29.5; wd = cv.m(DARKW); p = cv.rect(2, 16, 46, gy, wd, .5); cv.rect(2, 8, 46, 17, cv.m(GLASS), .78, part=p)
    cv.rect(2, 7, 46, 9, wd, .85, part=p); cv.rect(2, 8, 4, 17, wd, .6, part=p); cv.rect(44, 8, 46, 17, wd, .6, part=p); cv.rect(23, 8, 25, 17, wd, .6, part=p)
    cardrow(cv, 6, 10, 3, 6); cardrow(cv, 27, 10, 3, 6); cv.rect(5, 20, 43, 26, cv.m('#3a2a22'), .4, part=p); cardrow(cv, 8, 20, 6, 6, 4, 5)
    return cv
def f_bunks(w=32, n=1):
    cv = Cv(w, 42); gy = 39.5; wd = cv.m(WOOD); bl = cv.m('#5a8ae8'); sh = cv.m(PAPER)
    for k in range(n):
        x0 = 3 + k * 23; p = cv.rect(x0, 6, x0 + 3, gy, wd, .55); cv.rect(x0 + 19, 6, x0 + 22, gy, wd, .55, part=p)
        for y in (14, 29):
            cv.rect(x0, y, x0 + 22, y + 3, wd, .8, part=p); cv.rect(x0 + 3, y - 4, x0 + 19, y, bl if (k + y) % 2 else cv.m('#c0392b'), .7, part=p); cv.rect(x0 + 3, y - 5, x0 + 8, y - 1, sh, .9, part=p)
        for y in range(18, 28, 3): cv.rect(x0 + 19, y, x0 + 22, y + 1, wd, .85, part=p)
    q = cv.rect(w - 9, gy - 8, w - 2, gy, cv.m(DARKW), .55); cv.rect(w - 9, gy - 9, w - 2, gy - 7, cv.m(DARKW), .85, part=q); cv.px(w - 6, gy - 5, BRASS)
    return cv
def f_saw():
    cv = Cv(48, 30); gy = 27.5; wd = cv.m(WOOD); lg = cv.m('#8a5a34')
    for x in (6, 24):
        cv.cap(x, gy, x + 5, 15, 1.4, 1.4, wd); cv.cap(x + 8, gy, x + 3, 15, 1.4, 1.4, wd)
    p = cv.cap(3, 13, 34, 13, 4, 4, lg); cv.ell(34, 13, 3, 4, cv.m('#e0c08a'), part=p); cv.ell(34, 13, 1.3, 2, cv.m('#c8a468'), part=p)
    cv.rect(16, 4, 17.5, 14, cv.m(IRON), .85); cv.cap(12, 4, 21, 4, 1.5, 1.5, cv.m('#c0392b'))
    for k in range(4): cv.rect(37, gy - 4 - k * 4, 46, gy - 1 - k * 4, cv.m('#e0c08a'), .8 - k * .05)
    return cv
def f_stone():
    cv = Cv(48, 30); gy = 27.5; st = cv.m('#9a9aa2'); cv.rect(1, gy - 2, 47, gy, cv.m('#8a6a44'), .45); p = table(cv, 2, 30, 15, gy - 1, DARKW)
    q = cv.rect(6, 6, 20, 15, st, .7); cv.relit((cv.part == q) & (cv.X + cv.Y * .5 > 22), -.2); cv.cap(22, 12, 27, 8, 1, 1, cv.m(IRON)); cv.rect(24, 5, 30, 9, cv.m(WOOD), .7)
    for (x, y, w) in ((33, gy - 8, 12), (35, gy - 15, 9), (31, gy - 1, 0)):
        if w: r = cv.rect(x, y, x + w, y + 8, st, .62); cv.relit((cv.part == r) & (cv.Y < y + 2), .25)
    cv.ell(41, gy - 16.5, 2, 2, cv.m('#c88a48'))
    return cv
def f_press():
    cv = Cv(48, 50); gy = 47.5; ir = cv.m(IRON); br = cv.m(BRASS); p = cv.rect(6, 34, 42, gy, cv.m(DARKW), .5); cv.rect(4, 31, 44, 35, cv.m(WOOD), .85, part=p)
    for x in (8, 37): cv.rect(x, 6, x + 3, 32, ir, .6, part=p)
    cv.rect(6, 4, 42, 8, ir, .85, part=p); cv.rect(22.5, 1, 25.5, 22, ir, .8, part=p); cv.cap(14, 2, 34, 2, 1.6, 1.6, br); cv.ell(14, 2, 2.4, 2.4, br); cv.ell(34, 2, 2.4, 2.4, br)
    cv.rect(12, 21, 36, 25, ir, .7, part=p); cv.rect(15, 28, 33, 31, cv.m(PAPER), .9, part=p); cardrow(cv, 10, 38, 5, 6, 5, 7)
    return cv
def f_shelves(fill='crates', w=48, h=42, seed=1):
    cv = Cv(w, h); shelf(cv, 2, w - 2, 3, h - 2.5, 3, DARKW, fill, seed); return cv
def f_paper():
    cv = Cv(48, 42); gy = 39.5; wd = cv.m(WOOD); cv.rect(1, gy - 2, 47, gy, cv.m(DARKW), .45); p = cv.rect(3, 22, 27, gy - 2, wd, .55); cv.relit((cv.part == p) & ((cv.X % 6) < 1), -.18)
    for y in (24, 34): cv.rect(2, y, 28, y + 2, cv.m(IRON), .6, part=p)
    cv.ell(15, 22, 12, 3.5, cv.m('#e8e0c8'), part=p); cv.ell(15, 22, 9, 2.2, cv.m('#f6f0e0'), part=p)
    cv.rect(31, 6, 33, gy, wd, .6); cv.rect(43, 6, 45, gy, wd, .6); cv.rect(31, 7, 45, 9, wd, .85); cv.rect(31, 22, 45, 24, wd, .8)
    for k in range(3): cv.rect(33.5 + k * 3.5, 9, 36 + k * 3.5, 19, cv.m(PAPER), .9 - k * .06)
    for k in range(3): cv.rect(33.5 + k * 3.5, 24, 36 + k * 3.5, 33, cv.m('#e8e0c8'), .85 - k * .06)
    return cv
def f_ink():
    cv = Cv(32, 32); gy = 29.5; wd = cv.m(WOOD); p = cv.rect(4, 12, 28, gy, wd, .55); cv.relit((cv.part == p) & ((cv.X % 6) < 1), -.18)
    for y in (15, 25): cv.rect(3, y, 29, y + 2, cv.m(IRON), .6, part=p)
    cv.ell(16, 12, 12, 3.6, cv.m('#3a2a5a'), part=p); cv.ell(16, 12, 9, 2.2, cv.m('#2a2a6a'), part=p); cv.cap(22, 3, 20, 12, 1, 1, cv.m(DARKW)); cv.px(13, 11, '#6a6ae0'); cv.px(18, 12, '#6a6ae0')
    return cv
def f_cages():
    cv = Cv(32, 34); gy = 31.5; ir = cv.m(IRON)
    for (x0, y0, x1, y1) in ((2, 17, 17, gy), (16, 19, 30, gy), (7, 5, 22, 18)):
        p = cv.rect(x0, y0, x1, y1, cv.m('#3a3038'), .35); cv.rect(x0, y0, x1, y0 + 2, ir, .85, part=p); cv.rect(x0, y1 - 2, x1, y1, ir, .5, part=p)
        for x in range(int(x0), int(x1), 3): cv.rect(x, y0, x + 1, y1, ir, .7, part=p)
    cv.px(11, 12, '#ffe08a'); cv.px(14, 12, '#ffe08a'); cv.cap(24, 8, 29, 17, 1, 1, cv.m('#c8a468'))
    return cv
def f_forge():
    cv = Cv(48, 48); gy = 45.5; bk = cv.m('#8a4a3a'); p = cv.rect(3, 12, 30, gy, bk, .6); cv.relit((cv.part == p) & ((cv.Y % 5) < 1), -.2); cv.relit((cv.part == p) & (((cv.X + (cv.Y // 5 % 2) * 4) % 8) < 1), -.15)
    cv.poly([(1, 13), (8, 2), (25, 2), (32, 13)], cv.m(IRON), grad=(.85, .5), part=p); cv.rect(12, 0, 21, 3, cv.m(IRON), .5, part=p)
    cv.rect(8, 24, 25, 38, cv.m('#2a1a1a'), .3, part=p)
    for (x, y, c) in ((11, 34, '#e8b230'), (14, 31, '#ff8a3a'), (17, 33, '#ffe08a'), (20, 35, '#ff8a3a'), (13, 36, '#ff5a2a'), (19, 37, '#ff5a2a'), (16, 36, '#ffe08a')): cv.px(x, y, c, glow=True)
    ir = cv.m('#4a4a56'); q = cv.rect(34, 31, 46, 35, ir, .85); cv.rect(37, 35, 43, 40, ir, .55, part=q); cv.rect(35, 40, 45, gy, cv.m(DARKW), .55, part=q); cv.cap(32, 31, 34, 32, 1.4, 1, ir, part=q)
    cv.cap(40, 22, 44, 29, 1, 1, cv.m(WOOD)); cv.rect(37, 20, 44, 24, cv.m(IRON), .8)
    return cv
def f_kitchen():
    cv = Cv(48, 38); gy = 35.5; ir = cv.m('#4a4a56'); p = cv.rect(3, 18, 31, gy, ir, .55); cv.rect(2, 16, 32, 19, ir, .85, part=p); cv.rect(8, 23, 26, 32, cv.m('#2a1a1a'), .3, part=p)
    for (x, c) in ((12, '#ff8a3a'), (16, '#ffe08a'), (20, '#ff8a3a')): cv.px(x, 29, c, glow=True); cv.px(x + 1, 30, '#ff5a2a', glow=True)
    cv.poly([(4, 7), (10, 1), (24, 1), (30, 7)], ir, grad=(.8, .5)); q = cv.rect(8, 10, 17, 16, cv.m('#c88a48'), .7); cv.rect(7, 9, 18, 11, cv.m('#c88a48'), .9, part=q); cv.rect(21, 12, 28, 16, cv.m(IRON), .7)
    table(cv, 33, 47, 19, gy, WOOD); cv.ell(38, 17, 3, 2, cv.m('#c8a468')); cv.ell(43, 17, 2, 2, cv.m('#c0392b'))
    return cv
def f_workbench():
    cv = Cv(48, 36); gy = 33.5; wd = cv.m(DARKW); p = cv.rect(3, 2, 45, 17, wd, .42); cv.rect(3, 2, 45, 4, wd, .8, part=p)
    cv.cap(8, 6, 8, 14, 1, 1, cv.m(WOOD)); cv.rect(6, 5, 11, 8, cv.m(IRON), .8); cv.cap(16, 6, 20, 14, 1, 1, cv.m(IRON)); cv.cap(20, 6, 16, 14, 1, 1, cv.m(IRON))
    cv.rect(26, 6, 34, 8, cv.m(IRON), .8); cv.rect(26, 8, 28, 14, cv.m(WOOD), .7); cv.ell(40, 9, 3, 3, cv.m('#c8a468')); cv.ell(40, 9, 1.5, 1.5, wd)
    table(cv, 2, 46, 18, gy, WOOD); cv.rect(8, 14, 16, 18, cv.m(PAPER), .9); cv.rect(22, 15, 32, 18, cv.m('#c8a468'), .7); cv.rect(36, 13, 41, 18, cv.m(IRON), .7)
    return cv
def f_alchemy():
    cv = Cv(48, 38); gy = 35.5; table(cv, 2, 46, 20, gy, DARKW); gl = cv.m(GLASS)
    for (x, r, c) in ((9, 4, '#e85a6a'), (21, 3, '#6ac86a'), (31, 4.5, '#9a5ae0'), (41, 3, '#5a8ae8')):
        p = cv.ell(x, 20 - r, r, r, cv.m(c)); cv.rect(x - 1, 20 - 2 * r - 4, x + 1, 20 - 2 * r + 1, gl, .85, part=p); cv.px(x - 1, 20 - r - 1, '#ffffff')
    cv.cap(9, 9, 21, 12, .8, .8, gl); cv.cap(31, 7, 41, 12, .8, .8, gl); cv.rect(14, 24, 34, 31, cv.m('#3a2a22'), .4); cardrow(cv, 16, 24, 3, 6, 4, 6)
    return cv
def f_bar():
    cv = Cv(64, 48); gy = 45.5; shelf(cv, 6, 58, 2, 24, 2, DARKW, ('#c88a48', '#6ac86a', '#e8b230', '#c0392b', '#d8d0c0'), 4)
    for x in (10, 44):
        p = cv.ell(x + 5, 12, 6, 6, cv.m('#8a5a34')); cv.ell(x + 5, 12, 6, 6, cv.m(IRON), part=p); cv.ell(x + 5, 12, 4.6, 4.6, cv.m('#a8824e'), part=p); cv.px(x + 5, 15, BRASS)
    p = table(cv, 2, 62, 26, gy, WOOD, skirt=True); cv.rect(2, 30, 62, 32, cv.m(BRASS), .7, part=p)
    for x in (14, 30, 46): q = cv.rect(x, 20, x + 4, 26, cv.m('#c8a468'), .8); cv.rect(x, 19, x + 4, 21, cv.m(PAPER), .95, part=q)
    for x in (10, 28, 46): cv.rect(x + 3, 40, x + 5, gy, cv.m(IRON), .6); cv.ell(x + 4, 39, 4.5, 2, cv.m('#c0392b'))
    return cv
def f_library():
    cv = Cv(64, 44); gy = 41.5; shelf(cv, 2, 44, 3, gy, 3, DARKW, None, 7)
    wd = cv.m(WOOD); p = cv.rect(52, 26, 55, gy, wd, .55); cv.poly([(46, 26), (62, 21), (62, 24), (46, 29)], wd, grad=(.85, .6), part=p); cv.poly([(48, 24), (60, 20), (60, 22), (48, 26)], cv.m(PAPER), .92, part=p); cv.rect(49, gy - 2, 59, gy, wd, .5, part=p)
    cv.cap(58, 8, 58, 19, .8, .8, cv.m(BRASS)); cv.ell(58, 7, 2.5, 2.5, cv.m('#ffe08a'))
    return cv
def f_board():
    cv = Cv(48, 42); gy = 39.5; wd = cv.m(DARKW)
    for x in (6, 39): cv.rect(x, 4, x + 3, gy, wd, .55)
    p = cv.rect(3, 6, 45, 30, cv.m('#b08a5a'), .6); cv.rect(3, 6, 45, 8, wd, .85, part=p); cv.rect(3, 28, 45, 30, wd, .5, part=p)
    for (x, y, w, h, c) in ((7, 11, 8, 10, PAPER), (17, 10, 7, 8, '#e8e0c8'), (26, 12, 9, 11, PAPER), (37, 10, 6, 9, '#f0d8a0'), (17, 20, 7, 7, '#f0d8a0')):
        cv.rect(x, y, x + w, y + h, cv.m(c), .9, part=p); cv.px(x + w // 2, y, '#c0392b')
        for k in range(2, h - 2, 2): cv.px(x + 2, y + k, '#8a7a68'); cv.px(x + 3, y + k, '#8a7a68')
    sh = cv.m('#3a6a48'); q = cv.poly([(20, 0), (28, 0), (28, 4), (24, 7), (20, 4)], sh, grad=(.85, .55)); cv.px(24, 3, BRASS)
    return cv
def f_gallery():
    cv = Cv(64, 44); gy = 41.5; wl = cv.m('#5a1a24'); p = cv.rect(3, 3, 61, 34, wl, .6); cv.rect(3, 3, 61, 5, cv.m(BRASS), .85, part=p); cv.rect(3, 32, 61, 34, cv.m(DARKW), .6, part=p)
    for x in (5, 56): cv.rect(x, 34, x + 3, gy, cv.m(DARKW), .5, part=p)
    for k, x in enumerate((8, 21, 34, 47)):
        cv.rect(x, 9, x + 10, 27, cv.m(BRASS), .8, part=p); cv.rect(x + 1, 10, x + 9, 26, cv.m(PAPER), .9, part=p); cv.rect(x + 2, 11, x + 8, 20, cv.m(CARDS[k]), .7, part=p)
    for x in (14, 50): cv.rect(x, 34, x + 1.5, gy, cv.m(BRASS), .7); cv.ell(x + .7, 33.5, 1.6, 1.6, cv.m(BRASS))
    for x in range(16, 50, 2): cv.px(x, 36 + (1 if 22 < x < 44 else 0), '#c0392b')
    return cv
def f_tack():
    cv = Cv(48, 42); gy = 39.5; wd = cv.m(WOOD); p = cv.rect(2, 10, 46, 12, wd, .85)
    for x in (2, 22, 43): cv.rect(x, 6, x + 3, gy, wd, .55, part=p)
    cv.rect(5, 22, 22, 24, wd, .7, part=p); cv.rect(5, 30, 22, 32, wd, .6, part=p)
    q = cv.ell(34, 19, 8, 4.5, cv.m('#8a4a2a')); cv.ell(30, 16, 3, 3, cv.m('#8a4a2a'), part=q); cv.cap(36, 22, 37, 29, 1, 1, cv.m('#5a3a26')); cv.ell(37, 30, 2, 2, cv.m(IRON))
    cv.rect(27, 23, 41, 25, wd, .8)
    hy = cv.ell(13, gy - 4, 8, 4.5, cv.m('#e0c060')); cv.ell(10, gy - 7, 4, 3, cv.m('#e0c060'), part=hy); cv.rect(28, gy - 8, 40, gy, cv.m('#c8a468'), .6); cv.rect(28, gy - 9, 40, gy - 7, cv.m('#c8a468'), .9)
    return cv
def f_courier():
    cv = Cv(48, 36); gy = 33.5; table(cv, 2, 46, 19, gy, WOOD, skirt=True)
    for (x, w, h, c) in ((5, 9, 8, '#c8a468'), (15, 7, 5, '#b89058'), (9, 6, 5, '#d8b478')): q = cv.rect(x, 19 - h - (8 if c == '#d8b478' else 0), x + w, 19 - (8 if c == '#d8b478' else 0), cv.m(c), .75); cv.rect(x + w / 2 - .5, 19 - h - (8 if c == '#d8b478' else 0), x + w / 2 + .5, 19 - (8 if c == '#d8b478' else 0), cv.m('#c0392b'), .7, part=q)
    cv.rect(26, 13, 40, 19, cv.m(PAPER), .9); cv.px(29, 15, '#3a6ad0'); cv.px(33, 16, '#c0392b'); cv.px(36, 15, '#3a6ad0'); cv.cap(43, 8, 43, 18, .8, .8, cv.m(BRASS)); cv.cap(40, 10, 46, 10, .8, .8, cv.m(BRASS))
    return cv
reg('town_hall', f_counter(), 4, 1); reg('market_stall', f_case(), 3, 1); reg('cottage', f_bunks(32, 1), 2, 2); reg('townhouse', f_bunks(56, 2), 3, 2)
reg('lumber_camp', f_saw(), 3, 1); reg('quarry', f_stone(), 3, 1); reg('card_press', f_press(), 3, 2); reg('storehouse', f_shelves('crates'), 3, 1); reg('paper_mill', f_paper(), 3, 2)
reg('ink_vat', f_ink(), 2, 1); reg('trapper_hut', f_cages(), 2, 1); reg('forge', f_forge(), 3, 2); reg('kitchen', f_kitchen(), 3, 1); reg('workshop', f_workbench(), 3, 1)
reg('alchemist', f_alchemy(), 3, 1); reg('tavern', f_bar(), 4, 2); reg('library', f_library(), 4, 1); reg('guild_hall', f_board(), 3, 1); reg('museum', f_gallery(), 4, 1)
reg('stable', f_tack(), 3, 2); reg('caravan_post', f_courier(), 3, 1)

# ---- v10: stations that belong in a shop's back room, and tables for the front
def f_crate():
    # delivery crates, a crowbar, and the boards they come apart into
    cv = Cv(48, 34); gy = 31.5; wd = cv.m(WOOD); bx = cv.m('#c8a468'); p = table(cv, 2, 30, 19, gy, DARKW)
    q = cv.rect(6, 6, 22, 19, bx, .66); cv.rect(6, 6, 22, 8, bx, .9, part=q); cv.relit((cv.part == q) & (cv.Y > 8) & ((cv.X % 5) < 1), -.2); cv.rect(6, 12, 22, 13.5, cv.m('#8a6a3a'), .5, part=q)
    cv.poly([(9, 6), (20, 2), (21, 4), (10, 8)], bx, grad=(.95, .7), part=q)                                   # the lid, levered up
    cv.cap(19, 3, 29, 12, .9, .9, cv.m(IRON)); cv.cap(29, 12, 30.5, 10.5, .9, .7, cv.m(IRON))
    for k in range(5): cv.rect(34, gy - 3 - k * 3, 46, gy - k * 3, cv.m('#e0c08a'), .82 - k * .05)
    r2 = cv.rect(33, 8, 45, gy - 15, bx, .6); cv.rect(33, 8, 45, 10, bx, .9, part=r2); cv.rect(38, 11, 40, gy - 16, cv.m('#c0392b'), .7, part=r2)
    return cv
def f_ballast():
    # a bin of blimp ballast and a sorting tray
    cv = Cv(48, 32); gy = 29.5; wd = cv.m(DARKW); st = cv.m('#9a9aa2'); cv.rect(1, gy - 2, 47, gy, cv.m('#8a6a44'), .45); p = cv.rect(2, 13, 26, gy, wd, .5); cv.rect(2, 12, 26, 14.5, cv.m(IRON), .85, part=p); cv.rect(2, 22, 26, 23.5, cv.m(IRON), .6, part=p)
    for (x, y, r) in ((7, 11, 4), (14, 9, 4.5), (21, 11, 3.6), (11, 6, 3), (18, 5.5, 2.6)): cv.ell(x, y, r, r * .8, st, part=p)
    cv.ell(15, 8, 1.4, 1.2, cv.m('#c88a48'), part=p)
    table(cv, 29, 47, 18, gy, WOOD)
    for (x, r, c) in ((33, 2.4, '#9a9aa2'), (38, 1.8, '#9a9aa2'), (43, 2.2, '#c88a48')): cv.ell(x, 17 - r * .6, r, r * .8, cv.m(c))
    cv.cap(40, 6, 44, 12, .9, .9, cv.m(WOOD)); cv.rect(37, 4, 42, 7.5, cv.m(IRON), .8)
    return cv
def f_racks():
    # tiered trays under a skylight
    cv = Cv(48, 46); gy = 43.5; wd = cv.m(WOOD); so = cv.m('#5a3a26'); lf = cv.m('#4a9a48'); p = cv.rect(3, 4, 6, gy, wd, .55)
    cv.rect(42, 4, 45, gy, wd, .55, part=p); cv.rect(3, 2, 45, 5, wd, .85, part=p)
    for k, y in enumerate((14, 26, 38)):
        cv.rect(4, y, 44, y + 4, wd, .8 - k * .05, part=p); cv.rect(6, y - 2, 42, y, so, .5, part=p)
        for x in range(8, 42, 5):
            h = 3 + ((x * 7 + k * 5) % 5); cv.cap(x, y - 2, x + ((x + k) % 3 - 1), y - 2 - h, 1.3, .9, lf, part=p)
            if (x + k * 3) % 10 < 3: cv.px(x, y - 3 - h, ['#e85a6a', '#f0c040', '#9a5ae0'][k]); cv.px(x + 1, y - 3 - h, ['#e85a6a', '#f0c040', '#9a5ae0'][k])
    return cv
def f_armoury():
    # a rack of blades from the city smiths, and a grindstone to keep them keen
    cv = Cv(48, 40); gy = 37.5; wd = cv.m(DARKW); ir = cv.m('#c8d0d8'); cv.rect(1, gy - 2, 47, gy, cv.m('#8a6a44'), .45); p = cv.rect(2, 4, 28, 26, wd, .42); cv.rect(2, 4, 28, 6, wd, .85, part=p); cv.rect(4, gy - 4, 6, gy, wd, .5); cv.rect(24, gy - 4, 26, gy, wd, .5)
    cv.rect(2, 26, 28, gy - 3, wd, .5, part=p)
    for (x, h, hc) in ((7, 15, '#8a5a34'), (13, 17, '#c0392b'), (19, 13, '#3a6ad0')):
        cv.rect(x, 8, x + 2, 8 + h, ir, .85, part=p); cv.rect(x - 2, 8 + h, x + 4, 9.5 + h, cv.m(BRASS), .8, part=p); cv.rect(x, 9.5 + h, x + 2, 13 + h, cv.m(hc), .7, part=p)
    sh = cv.ell(24, 14, 3.4, 4.2, cv.m('#3a6a48'), part=p); cv.px(24, 14, BRASS)
    fr = cv.rect(32, 24, 34, gy, cv.m(WOOD), .55); cv.rect(44, 24, 46, gy, cv.m(WOOD), .55, part=fr); cv.rect(31, gy - 3, 47, gy, cv.m(WOOD), .5, part=fr)
    g = cv.ell(39, 22, 7.5, 7.5, cv.m('#9a9aa2'), part=fr); cv.ell(39, 22, 5.5, 5.5, cv.m('#8a8a92'), part=fr); cv.ell(39, 22, 1.6, 1.6, cv.m(IRON), part=fr)
    cv.cap(46, 22, 47, 28, .8, .8, cv.m(IRON), part=fr)
    return cv
def f_lockers(n=2):
    w = 16 * n; cv = Cv(w, 40); gy = 37.5; ir = cv.m('#6a8a9a')
    for k in range(n):
        x0 = 2 + k * 15; p = cv.rect(x0, 4, x0 + 13, gy, ir, .62); cv.rect(x0, 4, x0 + 13, 6, ir, .9, part=p); cv.rect(x0 + 6, 6, x0 + 7, gy, ir, .4, part=p)
        for xx in (x0 + 2, x0 + 8):
            for yy in (9, 11, 13): cv.rect(xx, yy, xx + 3, yy + 1, ir, .35, part=p)
            cv.px(xx + 3, 22, BRASS)
        cv.rect(x0, gy - 2, x0 + 13, gy, ir, .4, part=p)
    return cv
def f_staffroom():
    cv = f_lockers(1); big = Cv(48, 44); gy = 41.5
    for k in ('mat', 'lit', 'part'): getattr(big, k)[4:, :16] = getattr(cv, k)[:40, :]
    big.ramps = cv.ramps; big.outs = cv.outs; big._p = cv._p
    p = table(big, 19, 43, 24, gy, WOOD); big.rect(24, 19, 29, 24, big.m(PAPER), .9); big.rect(25, 18, 28, 20, big.m(PAPER), .95)          # mugs and a pot
    big.ell(36, 21, 3.4, 3, big.m('#c88a48')); big.cap(39, 20, 41, 18, .7, .6, big.m('#c88a48')); big.rect(35, 16.5, 37, 18.5, big.m('#c88a48'), .9)
    for x in (17, 41): q = big.rect(x, gy - 9, x + 6, gy - 7, big.m('#c0392b'), .8); big.rect(x + 1, gy - 7, x + 2.5, gy, big.m(DARKW), .5, part=q); big.rect(x + 3.5, gy - 7, x + 5, gy, big.m(DARKW), .5, part=q)
    bd = big.rect(20, 3, 42, 15, big.m('#b08a5a'), .6); big.rect(20, 3, 42, 5, big.m(DARKW), .85, part=bd)
    for (x, y, c) in ((23, 7, PAPER), (29, 6, '#f0d8a0'), (35, 8, PAPER)): big.rect(x, y, x + 4, y + 5, big.m(c), .9, part=bd); big.px(x + 2, y, '#c0392b')
    big.rect(30, 15, 32, 19, big.m(DARKW), .5, part=bd)
    return big
def f_playtables():
    # two tables laid for the Ring, stools round them
    cv = Cv(64, 40); gy = 37.5; felt = cv.m('#3a7a5a'); cv.rect(1, gy - 4, 63, gy, cv.m('#7a2a34'), .55); cv.rect(1, gy - 4, 63, gy - 3, cv.m(BRASS), .7)
    for k, x0 in enumerate((3, 35)):
        p = table(cv, x0, x0 + 26, 17, gy - 2, WOOD); cv.rect(x0 + 2, 17, x0 + 24, 20, felt, .75, part=p)
        for j in range(3): c = cv.rect(x0 + 4 + j * 7, 12 + (j % 2), x0 + 9 + j * 7, 18, cv.m(PAPER), .9); cv.rect(x0 + 5 + j * 7, 13 + (j % 2), x0 + 8 + j * 7, 16, cv.m(CARDS[(j + k * 2) % 5]), .7, part=c)
        for sx in (x0 + 1, x0 + 19): q = cv.ell(sx + 3, gy - 8, 3.6, 1.8, cv.m('#c0392b')); cv.rect(sx + 2.2, gy - 7, sx + 3.8, gy, cv.m(DARKW), .5, part=q)
    return cv
reg('lumber_camp', f_crate(), 3, 1); reg('quarry', f_ballast(), 3, 1); reg('farm', f_racks(), 3, 2); reg('forge', f_armoury(), 3, 1)
reg('cottage', f_lockers(2), 2, 1); reg('townhouse', f_staffroom(), 3, 2); reg('tavern', f_playtables(), 4, 2)

# ---- small pieces for the shop floor
def d_clock():
    cv = Cv(16, 38); gy = 35.5; wd = cv.m(DARKW); p = cv.rect(4, 12, 12, gy, wd, .55); cv.rect(3, 2, 13, 13, wd, .7, part=p); cv.rect(2, 1, 14, 3, wd, .9, part=p); cv.ell(8, 8, 3.4, 3.4, cv.m(PAPER), part=p)
    cv.px(8, 8, '#2a2a2a'); cv.px(8, 7, '#2a2a2a'); cv.px(9, 8, '#2a2a2a'); cv.rect(6, 16, 10, 30, cv.m('#3a2a22'), .35, part=p); cv.rect(7.5, 16, 8.5, 26, cv.m(BRASS), .8, part=p); cv.ell(8, 27, 1.8, 1.8, cv.m(BRASS), part=p)
    return cv
def d_lamp(tall=True):
    cv = Cv(14, 34 if tall else 26); gy = cv.h - 2.5; ir = cv.m('#4a4a56'); p = cv.rect(6.2, 9, 7.8, gy, ir, .7); cv.ell(7, gy - .5, 3.5, 1.4, ir, part=p)
    cv.poly([(2, 10), (5, 2), (9, 2), (12, 10)], cv.m('#ffe08a'), grad=(.95, .7), part=p)
    for (x, y) in ((6, 6), (7, 6), (7, 7)): cv.px(x, y, '#fff4c0', glow=True)
    return cv
def d_tank():
    cv = Cv(48, 36); gy = 33.5; p = cv.rect(3, 22, 45, gy, cv.m(DARKW), .5); cv.rect(2, 4, 46, 23, cv.m('#4ab0d8'), .7, part=p); cv.relit((cv.part == p) & (cv.Y < 8), .22)
    for x in (2, 44): cv.rect(x, 3, x + 2, 23, cv.m(IRON), .7, part=p)
    cv.rect(2, 3, 46, 5, cv.m(IRON), .9, part=p); cv.rect(4, 20, 44, 22, cv.m('#e0c88a'), .7, part=p)
    for (x, y, c) in ((10, 11, '#ff8a3a'), (22, 15, '#ffe08a'), (33, 9, '#e85a6a'), (38, 16, '#ff8a3a')): cv.px(x, y, c); cv.px(x + 1, y, c); cv.px(x + 2, y, c); cv.px(x - 1, y - 1, c); cv.px(x - 1, y + 1, c); cv.px(x + 2, y, '#2a2a2a')
    for (x, h) in ((8, 6), (17, 9), (29, 5), (41, 8)): cv.cap(x, 20, x + 1, 20 - h, .7, .5, cv.m('#3a9a5a'), part=p)
    return cv
def d_rope():
    cv = Cv(16, 20); gy = 17.5; br = cv.m(BRASS); p = cv.rect(7.2, 5, 8.8, gy, br, .7); cv.ell(8, 4.5, 2, 2, br, part=p); cv.ell(8, gy - .3, 3, 1.3, br, part=p)
    for x in range(0, 16): cv.px(x, 8 + int(2.2 * (1 - abs((x % 16) - 7.5) / 7.5) * -1 + 2), '#c0392b')
    return cv
def d_lowshelf():
    cv = Cv(16, 22); shelf(cv, 0, 16, 3, 19.5, 2, DARKW, None, 3); return cv
def d_pot(leaf, bloom=None):
    cv = Cv(22, 38); gy = 35.5; pt = cv.m('#b8623a'); p = cv.poly([(6, 26), (16, 26), (14.5, gy), (7.5, gy)], pt, grad=(.8, .5)); cv.rect(5, 24, 17, 27, pt, .9, part=p)
    cv.cap(11, 25, 11, 14, 1.2, 1, cv.m('#6a4a30'), part=p); lf = cv.m(leaf)
    for (x, y, r) in ((11, 9, 7), (6, 13, 4.5), (16, 13, 4.5), (11, 4.5, 4)): cv.ell(x, y, r, r * .85, lf, part=p)
    if bloom:
        for (x, y) in ((7, 7), (14, 5), (10, 11), (16, 12), (5, 13), (12, 2)): cv.px(x, y, bloom); cv.px(x + 1, y, bloom)
    return cv
def d_standee():
    cv = Cv(16, 32); gy = 29.5; p = cv.rect(2, 2, 14, 25, cv.m(PAPER), .9); cv.rect(3, 3, 13, 16, cv.m('#5a8ae8'), .7, part=p); cv.ell(8, 10, 3, 3.4, cv.m('#e8b230'), part=p); cv.px(7, 9, '#2a2a2a'); cv.px(9, 9, '#2a2a2a')
    cv.rect(4, 18, 12, 19, cv.m('#8a7a68'), .6, part=p); cv.rect(4, 21, 10, 22, cv.m('#8a7a68'), .6, part=p); cv.poly([(3, 25), (13, 25), (15, gy), (1, gy)], cv.m(DARKW), grad=(.7, .5), part=p)
    return cv
reg('well', d_clock(), 1, 1); reg('lamp', d_lamp(), 1, 1); reg('brazier', d_lamp(False), 1, 1); reg('fountain', d_tank(), 3, 1); reg('fence', d_rope(), 1, 1); reg('hedge', d_lowshelf(), 1, 1)
reg('oak', d_pot('#3a8a4a'), 1, 1); reg('blossom', d_pot('#e88ab0', '#ffd0e0'), 1, 1); reg('stone_marker', d_standee(), 1, 1)

# ---- the shop's front on the street, one for each size of business
def sign_card(cv, x, y):
    q = cv.rect(x - 9, y - 6, x + 9, y + 6, cv.m(DARKW), .6); cv.rect(x - 8, y - 5, x + 8, y + 5, cv.m('#f0e0b0'), .9, part=q)
    cv.rect(x - 5, y - 3, x - 1, y + 3, cv.m('#c0392b'), .7, part=q); cv.rect(x + 1, y - 3, x + 5, y + 3, cv.m('#3a6ad0'), .7, part=q)
def chimney(cv, x, top, base, col='#6a5a52'):
    m = cv.m(col); p = cv.rect(x, top, x + 7, base, m, .6); cv.rect(x - 1, top, x + 8, top + 3, m, .85, part=p); return p
def shop_front(lv):
    if lv == 1:
        cv = house(80, 58, '#c0392b', 'wood', .52, True, 2, False, door_x=40); sign_card(cv, 40, 24)
    elif lv == 2:
        cv = house(96, 70, '#3a6a9a', 'plaster', .5, True, 2, True, door_x=48, wide_door=True); sign_card(cv, 48, 30)
    elif lv == 3:
        cv = house(112, 84, '#3a6a9a', 'plaster', .42, True, 4, True, banner='#c0392b', door_x=56, wide_door=True); sign_card(cv, 56, 32)
        for x in (18, 34, 70, 86): g = cv.rect(x, 40, x + 8, 49, cv.m('#4a3226'), .5); cv.rect(x + 1, 41, x + 7, 48, cv.m('#ffd884'), .85, part=g)
    elif lv == 4:
        cv = house(128, 84, '#7a5a3a', 'wood', .42, True, 2, False, door_x=64, wide_door=True); sign_card(cv, 64, 28)
        for x in (10, 100): q = cv.rect(x, 62, x + 16, 81.5, cv.m('#6a4a30'), .5); cv.relit((cv.part == q) & ((cv.X % 4) < 1), -.2); cv.rect(x, 62, x + 16, 64, cv.m(IRON), .8, part=q)
        for (x, y) in ((30, 72), (84, 72), (38, 74)): cv.rect(x, y, x + 9, 81.5, cv.m('#c8a468'), .7)
    elif lv == 5:
        cv = Cv(144, 100); a = house(144, 86, '#4a4a56', 'stone', .4, True, 4, False, door_x=72, wide_door=True)
        for k in ('mat', 'lit', 'part'): getattr(cv, k)[14:, :] = getattr(a, k)[:86, :]
        cv.ramps = a.ramps; cv.outs = a.outs; cv._p = a._p; cv.over[14:] = a.over[:86]; cv.glow[14:] = a.glow[:86]
        for x in (22, 108): p = chimney(cv, x, 1, 22, '#8a4a3a'); cv.relit((cv.part == p) & ((cv.Y % 5) < 1), -.18)
        sign_card(cv, 72, 46)
        for x in (16, 36, 96, 116): g = cv.rect(x, 54, x + 10, 62, cv.m('#3a3a46'), .5); cv.rect(x + 1, 55, x + 9, 61, cv.m('#ffd884'), .85, part=g); cv.rect(x + 4.5, 55, x + 5.5, 61, cv.m('#3a3a46'), .5, part=g)
    else:
        cv = Cv(160, 112); a = house(160, 92, '#2f5a8a', 'stone', .4, True, 4, False, banner='#e8b230', door_x=80, wide_door=True)
        for k in ('mat', 'lit', 'part'): getattr(cv, k)[20:, :] = getattr(a, k)[:92, :]
        cv.ramps = a.ramps; cv.outs = a.outs; cv._p = a._p; cv.over[20:] = a.over[:92]; cv.glow[20:] = a.glow[:92]
        for x in (20, 132): p = chimney(cv, x, 3, 30, '#8a4a3a'); cv.relit((cv.part == p) & ((cv.Y % 5) < 1), -.18)
        st = cv.m('#9a9aa2'); t = cv.rect(68, 8, 92, 30, st, .66); cv.poly([(65, 9), (80, 0), (95, 9)], cv.m('#2f5a8a'), grad=(.9, .55), part=t); cv.ell(80, 18, 6, 6, cv.m(PAPER), part=t); cv.px(80, 18, '#2a2a2a'); cv.px(80, 16, '#2a2a2a'); cv.px(82, 18, '#2a2a2a')
        sign_card(cv, 80, 50)
        for x in (14, 34, 54, 98, 118, 138): g = cv.rect(x, 58, x + 10, 67, cv.m('#3a3a46'), .5); cv.rect(x + 1, 59, x + 9, 66, cv.m('#ffd884'), .85, part=g); cv.rect(x + 4.5, 59, x + 5.5, 66, cv.m('#3a3a46'), .5, part=g)
    return cv
def shop_grand(W_, body, top, roof, tower_roof, towers):
    """The shop grown past its sixth front: wider and taller again, in the same stone, with a clock tower for each wing it has added."""
    cv = Cv(W_, body + top); a = house(W_, body, roof, 'stone', .4, True, 4, False, banner='#e8b230', door_x=W_ // 2, wide_door=True)
    for k in ('mat', 'lit', 'part'): getattr(cv, k)[top:, :] = getattr(a, k)[:body, :]
    cv.ramps = a.ramps; cv.outs = a.outs; cv._p = a._p; cv.over[top:] = a.over[:body]; cv.glow[top:] = a.glow[:body]
    for x in (18, W_ - 26): p = chimney(cv, x, top - 17, top + 10, '#8a4a3a'); cv.relit((cv.part == p) & ((cv.Y % 5) < 1), -.18)
    st = cv.m('#9a9aa2')
    for cx in towers:
        t = cv.rect(cx - 12, top - 12, cx + 12, top + 10, st, .66); cv.poly([(cx - 15, top - 11), (cx, top - 22), (cx + 15, top - 11)], cv.m(tower_roof), grad=(.9, .55), part=t)
        cv.ell(cx, top - 2, 6, 6, cv.m(PAPER), part=t); cv.px(cx, top - 2, '#2a2a2a'); cv.px(cx, top - 4, '#2a2a2a')
    sign_card(cv, W_ // 2, top + 30)
    n = (W_ - 28) // 20
    for i in range(n):
        x = 14 + i * 20
        if abs(x + 5 - W_ // 2) < 18: continue
        g = cv.rect(x, top + 38, x + 10, top + 47, cv.m('#3a3a46'), .5); cv.rect(x + 1, top + 39, x + 9, top + 46, cv.m('#ffd884'), .85, part=g); cv.rect(x + 4.5, top + 39, x + 5.5, top + 46, cv.m('#3a3a46'), .5, part=g)
    return cv
for lv in range(1, 7): reg(f'shop_{lv}', shop_front(lv), 6, 3)
reg('shop_7', shop_grand(176, 100, 24, '#2f5a8a', '#2f5a8a', (88,)), 6, 3)
reg('shop_8', shop_grand(192, 108, 28, '#6a2a4a', '#e8b230', (60, 132)), 6, 3)

# ---- v12: the finishing room. Each of these needs something that only the more dangerous islands have.
def f_foil():
    # a hand press with a heated plate, a book of gold leaf, and the cards it has gilded
    cv = Cv(48, 36); gy = 33.5; ir = cv.m(IRON); gd = cv.m('#f0c030'); p = table(cv, 2, 46, 20, gy, DARKW)
    for x in (8, 24): cv.rect(x, 4, x + 2.4, 20, ir, .6)
    cv.rect(6, 2, 28, 6, ir, .85); q = cv.rect(9, 12, 25, 16, ir, .7); cv.rect(10, 16, 24, 17.2, gd, .95, part=q); cv.rect(15.5, 6, 18.5, 12, ir, .8)
    cv.cap(17, 3, 33, -1 + 3, 1.3, 1.3, cv.m(BRASS)); cv.ell(33, 2, 2.4, 2.4, cv.m('#c0392b'))
    cv.rect(11, 18, 23, 20, cv.m(PAPER), .9)
    b = cv.rect(31, 13, 44, 20, cv.m('#6a2a2a'), .6); cv.rect(32, 12, 43, 14, gd, .95, part=b); cv.rect(32, 14.5, 43, 15.5, gd, .8, part=b)
    for i in range(4): c = cv.rect(8 + i * 8, 24, 14 + i * 8, 32, cv.m(PAPER), .85); cv.rect(9 + i * 8, 25, 13 + i * 8, 29, gd, .9 - i * .06, part=c)
    for (x, y) in ((12, 16), (20, 17), (36, 12), (10, 25), (27, 26)): cv.px(x, y, (255, 250, 210), True)
    return cv
def f_holo():
    # an iron cabinet with a window of prism glass, rollers below, and a tray of cards that catch the light
    cv = Cv(48, 52); gy = 49.5; ir = cv.m(IRON); dk = cv.m('#2a2a34'); p = cv.rect(5, 6, 43, gy, ir, .56); cv.rect(4, 4, 44, 8, ir, .86, part=p); cv.relit((cv.part == p) & (cv.X > 34), -.14)
    w = cv.rect(10, 11, 38, 27, dk, .3, part=p)
    for i, c in enumerate(('#ff6a8a', '#ffb04a', '#fff08a', '#8af0a0', '#8ad8ff', '#b08aff')):
        m = cv.m(c); cv.poly([(11 + i * 4.4, 26), (15.5 + i * 4.4, 26), (20 + i * 4.4, 12), (15.5 + i * 4.4, 12)], m, .8, part=p)
    cut = (cv.part == p) & ((cv.X < 10) | (cv.X >= 38)) & (cv.Y >= 11) & (cv.Y < 27) & (cv.mat > ir + 1); cv.mat[cut] = ir; cv.lit[cut] = .56
    cv.rect(10, 11, 38, 12, dk, .3, part=p); cv.rect(10, 26, 38, 27, dk, .3, part=p)
    for y in (31, 36): cv.cap(10, y, 38, y, 1.8, 1.8, cv.m('#9a9aa8'))
    cv.ell(41, 33.5, 3, 3, cv.m(BRASS)); cv.px(41, 33, (120, 90, 20))
    t = cv.rect(8, 41, 40, gy, cv.m(DARKW), .5); cv.rect(7, 40, 41, 42.5, cv.m(WOOD), .85, part=t)
    for i, c in enumerate(('#8ad8ff', '#ff9ae8', '#fff08a', '#8af0a0')): q = cv.rect(11 + i * 7, 43, 16 + i * 7, 49, cv.m(PAPER), .85); cv.rect(12 + i * 7, 44, 15 + i * 7, 47, cv.m(c), .9, part=q)
    for (x, y) in ((16, 15), (27, 21), (33, 14), (13, 44), (27, 45)): cv.px(x, y, (255, 255, 255), True)
    return cv
def f_grading():
    # a clerk's desk: a lamp, a loupe on its stand, and cards sealed in clear slabs with a label across the top
    cv = Cv(48, 36); gy = 33.5; p = table(cv, 2, 46, 20, gy, WOOD, skirt=True); br = cv.m(BRASS); gl = cv.m(GLASS); ms = cv.m('#dfe8ff')
    cv.rect(6, 19, 9, 20, br, .6); cv.cap(7.5, 19, 7.5, 9, .8, .8, br); cv.cap(7.5, 9, 13, 6, .8, .8, br); l = cv.poly([(10, 6), (17, 6), (19, 11), (9, 11)], cv.m('#3a7a5a'), grad=(.9, .6)); cv.rect(11, 11, 17, 12, cv.m('#ffe9a8'), .98)
    cv.rect(22, 17, 30, 20, cv.m(PAPER), .9); cv.rect(23.5, 17.6, 28.5, 19.4, cv.m('#9a5ae0'), .8)
    cv.cap(26, 15, 30, 9, .7, .7, cv.m(IRON)); r = cv.ell(31.5, 7.5, 3.6, 3.6, cv.m(IRON)); cv.ell(31.5, 7.5, 2.4, 2.4, gl, flat=.9, part=r)
    for i in range(3):
        x = 35 + i * 1.5; y = 8 + i * 4; s_ = cv.rect(x, y, x + 9, y + 12, gl, .8 - i * .06); cv.rect(x, y, x + 9, y + 3, ms, .95, part=s_); cv.rect(x + 2, y + 4.5, x + 7, y + 10.5, cv.m(CARDS[i]), .75, part=s_)
    cardrow(cv, 6, 24, 4, 7, 5, 7); cv.px(16, 12, (255, 240, 180), True)
    return cv
def f_master():
    # the big press: a brass screw between dark iron posts, a bed for one card at a time, and a ball of starglass over it all
    cv = Cv(64, 62); gy = 59.5; ir = cv.m('#4a4a58'); br = cv.m(BRASS); sg = cv.m('#3a2a6a'); p = cv.rect(6, 44, 58, gy, cv.m(DARKW), .5); cv.rect(4, 40, 60, 45, cv.m(WOOD), .86, part=p); cv.relit((cv.part == p) & (cv.Y > 45) & ((cv.X % 9) < 1), -.16)
    for x in (9, 50): q = cv.rect(x, 12, x + 5, 41, ir, .6, part=p); cv.relit((cv.part == p) & (cv.X >= x + 3.4) & (cv.X < x + 5) & (cv.Y < 41) & (cv.Y > 12), -.18)
    cv.rect(6, 9, 58, 15, ir, .86, part=p); cv.rect(29.5, 15, 34.5, 30, br, .8, part=p); cv.relit((cv.part == p) & (cv.mat == br) & ((cv.Y % 3) < 1), -.2)
    cv.rect(16, 29, 48, 34, ir, .72, part=p); cv.rect(20, 36, 44, 40, cv.m(PAPER), .92, part=p); cv.rect(22, 37, 42, 39, cv.m('#9a5ae0'), .8, part=p)
    cv.cap(18, 7, 46, 7, 1.6, 1.6, br); cv.ell(18, 7, 2.6, 2.6, br); cv.ell(46, 7, 2.6, 2.6, br)
    o = cv.ell(32, 4.5, 4.4, 4.4, sg); cv.ell(31, 3.5, 1.6, 1.6, cv.m('#c8a8ff'), flat=.95, part=o); cv.glow[0:9, 27:37] = True
    for (x, y) in ((29, 6), (35, 3), (33, 7)): cv.px(x, y, (255, 255, 255), True)
    cardrow(cv, 10, 49, 7, 6.5, 5, 7)
    return cv
def f_stand():
    # an armour stand: a wooden dummy in a cuirass and helm, boots under it, gloves on the peg beside
    cv = Cv(32, 44); gy = 41.5; wd = cv.m(WOOD); ir = cv.m('#9aa2b0'); gd = cv.m(BRASS); lt = cv.m('#8a5a34')
    cv.rect(6, gy - 2, 26, gy, cv.m(DARKW), .5); cv.rect(15, 22, 17, gy - 2, wd, .6)
    b = cv.poly([(9, 12), (23, 12), (22, 26), (10, 26)], ir, grad=(.9, .5)); cv.relit((cv.part == b) & (cv.X > 19), -.16); cv.rect(9, 12, 23, 13.5, gd, .85, part=b); cv.rect(10, 22, 22, 23.2, gd, .7, part=b)
    cv.ell(8, 13.5, 2.6, 2.4, ir); cv.ell(24, 13.5, 2.6, 2.4, ir)
    h = cv.ell(16, 7, 4.6, 5, ir); cv.rect(11.5, 8, 20.5, 9.2, gd, .8, part=h); cv.rect(15.4, 9, 16.6, 12, cv.m('#3a3a44'), .4, part=h); cv.px(14, 4, (255, 255, 255))
    for x in (10, 18): q = cv.rect(x, gy - 9, x + 4, gy - 2, lt, .6); cv.rect(x, gy - 4, x + 6, gy - 2, lt, .5, part=q)
    cv.rect(27, 16, 28, gy - 2, wd, .6); g = cv.rect(25, 18, 30, 23, lt, .7); cv.rect(25, 18, 30, 19.2, cv.m('#c89a5a'), .8, part=g)
    return cv
reg('armour_stand', f_stand(), 2, 2)
reg('foil_stamp', f_foil(), 3, 1); reg('holo_printer', f_holo(), 3, 2); reg('grading_desk', f_grading(), 3, 1); reg('master_press', f_master(), 4, 2)


# ------------------------------------------------------------------ the properties on Mill Row: an empty lot for sale, and the four works it can become
def sale_extra(cv):
    # boarded up and for sale: planks nailed across both windows, a board on a post by the door
    w, h = cv.w, cv.h; gy = h - 2.5; bm = cv.m('#7a6650'); rd = cv.m('#c0392b'); wt = cv.m('#f6f0e0'); fr = cv.m('#4a3226')
    for wx in (9.5, 20.5):
        cv.rect(wx + .5, gy - 12.5, wx + 6.5, gy - 5.5, cv.m('#2a2430'), .5)
        cv.cap(wx - 1, gy - 12, wx + 8, gy - 6, .9, .9, bm, flat=.7); cv.cap(wx - 1, gy - 6, wx + 8, gy - 12, .9, .9, bm, flat=.55)
    p = cv.rect(w - 12, gy - 16, w - 10.5, gy, fr, .5); b = cv.rect(w - 19, gy - 22, w - 4, gy - 13, rd, .7); cv.rect(w - 17.5, gy - 19, w - 5.5, gy - 16, wt, .9, part=b)
def paper_sign(): return [(2, 0, '#b8b0a0'), (3, 0, '#b8b0a0'), (4, 0, '#b8b0a0'), (5, 0, '#b8b0a0'), (6, 0, '#b8b0a0')] + [(x, y, '#ffffff') for x in range(2, 7) for y in range(1, 6)] + [(x, y, '#9a9aa8') for x in (3, 4, 5) for y in (2, 4)]
def crate_sign(): return [(x, y, '#a8824e') for x in range(1, 8) for y in range(1, 6)] + [(x, 3, '#5a4030') for x in range(1, 8)] + [(4, y, '#5a4030') for y in range(1, 6)]
def drop_sign(): return [(4, 0, '#3aa0d8'), (3, 1, '#3aa0d8'), (4, 1, '#3aa0d8'), (5, 1, '#3aa0d8'), (2, 2, '#d83a8a'), (3, 2, '#d83a8a'), (4, 2, '#d83a8a'), (5, 2, '#f0d030'), (6, 2, '#f0d030'), (2, 3, '#d83a8a'), (3, 3, '#2a2a32'), (4, 3, '#2a2a32'), (5, 3, '#f0d030'), (6, 3, '#f0d030'), (3, 4, '#2a2a32'), (4, 4, '#2a2a32'), (5, 4, '#2a2a32')]
def inkworks_extra(cv):
    # four barrels of ink out front, a lid of each colour
    w, h = cv.w, cv.h; wd = cv.m('#7a5636'); hoop = cv.m('#6a6a72')
    for i, c in enumerate(('#3aa0d8', '#d83a8a', '#f0d030', '#2a2a32')):
        x = w - 27 + i * 6.2; y = h - 5.5 - (1.5 if i % 2 else 0)
        p = cv.cap(x, y, x, y - 7, 2.9, 3.1, wd); cv.ell(x, y - 7, 3.0, 1.3, cv.m(c), flat=.8, part=p); cv.relit((cv.part == p) & (abs(cv.Y - (y - 3.5)) < .6) & (cv.mat == wd), -.3)
def packplant_extra(cv):
    # crates stacked by the loading door, a band of colour on each
    w, h = cv.w, cv.h; gy = h - 2.5; wd = cv.m('#b89058'); dk = cv.m('#7a5636')
    for i, (x, y, c) in enumerate(((w - 24, gy, '#e85a6a'), (w - 15, gy, '#5a8ae8'), (w - 19.5, gy - 8, '#6ac86a'))):
        p = cv.rect(x, y - 8, x + 8.5, y, wd, .75); cv.rect(x, y - 8, x + 8.5, y - 7, dk, .6, part=p); cv.rect(x, y - 1, x + 8.5, y, dk, .5, part=p); cv.rect(x + 1.5, y - 5.5, x + 7, y - 3, cv.m(c), .85, part=p)
reg('works_sale', house(64, 54, '#6e6862', 'wood', .5, True, 2, False, seed=3, door_x=40), 4, 2, sale_extra)
reg('works_empty', house(64, 54, '#6e6862', 'wood', .5, True, 2, False, seed=3, door_x=40), 4, 2)
reg('works_paper', house(64, 54, '#c8a050', 'plaster', .5, True, 1, False, sign=paper_sign(), door_x=24), 4, 2, mill_extra)
reg('works_ink', house(64, 56, '#3a4a7a', 'stone', .5, True, 1, True, sign=drop_sign(), door_x=22), 4, 2, inkworks_extra)
reg('works_print', house(64, 56, '#9a3a3a', 'stone', .5, True, 2, True, sign=icon_pts('card'), door_x=36), 4, 2, press_extra)
reg('works_pack', house(64, 54, '#7a5a3a', 'wood', .52, True, 1, False, sign=crate_sign(), door_x=24, wide_door=True), 4, 2, packplant_extra)

names = sorted(B, key=lambda n: -B[n]['img'].height); W = 768; x = y = rowh = 0; meta = {}
for n in names:
    im = B[n]['img']
    if x + im.width > W: x = 0; y += rowh; rowh = 0
    meta[n] = dict(x=x, y=y, w=im.width, h=im.height, tw=B[n]['tw'], th=B[n]['th']); x += im.width; rowh = max(rowh, im.height)
atlas = Image.new('RGBA', (W, y + rowh), (0, 0, 0, 0))
for n in names: atlas.paste(B[n]['img'], (meta[n]['x'], meta[n]['y']))
bc = Cv(72, 44); blimp_parts(bc, 38, 16); bc.render(contact=False).save('../assets/ui/blimp.png')
atlas.save(f'{OUT}/buildings.png'); json.dump(meta, open('../data/buildings_atlas.json', 'w'))
print(len(names), atlas.size, [n for n in names if components(B[n]['img']) != 1])

