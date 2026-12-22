"""0.92.0 (cityin): every shop fixture and station, built as a small solid model and drawn from all four sides with the art guide's
renderer (art92_cityin_vox.py: palette ramps, light from the top left, selective outlines, soft contact shadows). The models are the
0.88.0 machines (each model of each station its own machine, moving through a whole stroke of its work), carried over and redrawn, with
the smelter, the tannery, the loom and the crafting table built as machines of their own, and every model better made than the one before.
Run from art_src:   python3 art92_cityin_fixtures.py             (paints assets/buildings/fixtures.png, updates data/fixtures_atlas.json)
                    python3 art92_cityin_fixtures.py sheet a b    (a 4x sheet of the named fixtures, every turn, in PREVIEW)
                    python3 art92_cityin_fixtures.py frames a b   (their frames side by side)
Atlas keys are '<fixture>_<turn>' (turn 0 faces the viewer, 1 left, 2 away, 3 right) and '<fixture>_<turn>_f<frame>' for a working machine.
Only this generator's own keys are touched: they are packed above y = 2700 (the stations band below it is left as it stands).
"""
import sys, json, random, re, os
import numpy as np
from PIL import Image, ImageDraw
from art92_cityin_vox import Vox, C, shade, rgb, mid, M, HEX, spec, col_of, look, MATS, RAMPS, PAL, report, report_line, sheet, P, PREVIEW, load_json

# The colours the older models were written in, each given its material: a palette ramp and the step its lit top shows (a front is a
# step darker, a shaded face two). Colours not listed snap to the nearest palette step.
HEX.update({
    '#a8824e': ('wood', 3), '#6a4a30': ('wood_dark', 2), '#6a6a76': ('iron', 3), '#e8b230': ('brass', 4), '#f6f0e0': ('ui_paper', 4),
    '#9ad4f0': ('ice', 3), '#c8a468': ('wood_light', 2), '#86a4b8': ('steel', 3), '#c0392b': ('cloth_red', 2), '#3f8a5a': ('cloth_green', 2),
    '#3a3a46': ('slate', 2), '#7a3a4a': ('cloth_red', 1), '#3a2a22': ('wood_dark', 1), '#2a2a32': ('ink', 2), '#7a5a10': ('brass', 1),
    '#b89058': ('wood', 4), '#d8d0c0': ('cloth_white', 2), '#7a4a2e': ('wood', 2), '#b4b4c0': ('steel', 4), '#b8b0a0': ('cloth_white', 1),
    '#ffffff': ('cloth_white', 4), '#3a3844': ('slate', 1), '#7c8494': ('steel', 2), '#e8e8f0': ('silver', 4), '#9a7444': ('wood', 3),
    '#5a5a66': ('iron', 2), '#5a5866': ('iron', 2), '#2f5a8a': ('cloth_blue', 2), '#4a4a56': ('iron', 1), '#c8ccd4': ('silver', 3),
    '#8a2a3a': ('cloth_red', 1), '#4a3426': ('wood_dark', 1), '#9a9aa2': ('iron', 4), '#8a8a96': ('iron', 3), '#3b5c8a': ('cloth_blue', 2),
    '#b8443a': ('cloth_red', 3), '#e84a4a': ('cloth_red', 3), '#4e4c58': ('iron', 2), '#5c6270': ('steel', 1), '#aab2c0': ('steel', 4),
    '#c87a4a': ('copper', 2), '#b8603a': ('clay', 2), '#82828c': ('stone', 3), '#9a968c': ('stone_warm', 3), '#e4e0d8': ('marble', 3),
    '#2a2a3a': ('ink', 2), '#2f5a48': ('cloth_green', 1), '#2a3450': ('cloth_navy', 1), '#f0ece0': ('cloth_white', 3), '#b9a06a': ('straw', 2),
    '#e8c040': ('cloth_yellow', 3), '#2a1c18': ('wood_dark', 0), '#d8a44a': ('fire', 4), '#c89a44': ('brass', 3), '#f6dc8a': ('light_warm', 2),
    '#ffe06a': ('fire', 4), '#ffb040': ('fire', 3), '#fff6c0': ('fire', 5), '#ff8a3a': ('cloth_orange', 3), '#ffd04a': ('gold', 4),
    '#ffd84a': ('gold', 4), '#ffe89a': ('gold', 5), '#d8f0ff': ('ice', 4), '#bcdcf0': ('ice', 3), '#bfe8ff': ('ice', 4), '#f0e8c8': ('ui_paper', 3),
    '#dcd6c6': ('cloth_white', 2), '#c8c0ae': ('cloth_white', 1), '#e4dece': ('cloth_white', 2), '#cfc8b4': ('ui_paper', 1),
})
WOOD, DARKW, IRON, BRASS, PAPER, GLASS = '#a8824e', '#6a4a30', '#6a6a76', '#e8b230', '#f6f0e0', '#9ad4f0'
PALE, STEEL, RED, FELT, SLATE = '#c8a468', '#86a4b8', '#c0392b', '#3f8a5a', '#3a3a46'
CARDS = (('rarity_mythic', 2), ('rarity_rare', 2), ('rarity_epic', 2), ('rarity_uncommon', 2), ('berry', 3))      # the pictures on cards: gold, blue, violet, green, red
CARDBACK = '#7a3a4a'
F = {}


FR = {}                                       # name -> its frames, for a fixture with moving parts
UD = (0, 1, 2, 1)                             # down and back up again over four frames


def fixture(name, tw, th, h=56, frames=1):
    """frames > 1: the builder takes (v, ph) and is run once for each frame, moving what moves."""
    def deco(fn):
        if frames == 1: v = Vox(tw, th, h); fn(v); F[name] = v; return fn
        FR[name] = []
        for ph in range(frames): v = Vox(tw, th, h); fn(v, ph); FR[name].append(v)
        F[name] = FR[name][0]; return fn
    return deco


# ------------------------------------------------------------------ parts shared by many fixtures
def table(v, x0, y0, x1, y1, top, col=WOOD, thick=3, skirt=False, seam=8, leg=2):
    """A table: slab on four legs, or on a planked body when skirt is set."""
    if skirt: v.box(x0 + 1, y0 + 1, 0, x1 - 1, y1 - 1, top - thick, col, seam=('x', seam))
    else:
        for lx in (x0 + 1, x1 - 1 - leg):
            for ly in (y0 + 1, y1 - 1 - leg): v.box(lx, ly, 0, lx + leg, ly + leg, top - thick, shade(rgb(col), -1))
        v.box(x0 + 1, y0 + 1, top - thick - 2, x1 - 1, y1 - 1, top - thick, shade(rgb(col), -1))      # the apron under the slab
    v.box(x0, y0, top - thick, x1, y1, top, col)


def card_flat(v, x, y, z, c, along='y'):
    """A card lying on a surface."""
    w, d = (4, 5) if along == 'y' else (5, 4)
    v.box(x, y, z, x + w, y + d, z + 1, PAPER); v.box(x + 1, y + 1, z, x + w - 1, y + d - 1, z + 1, c)


def card_up(v, x, y, z, c, w=5, h=7, face='f'):
    """A card standing on edge, picture toward `face`."""
    if face in 'fb':
        fy, by = (y + 1, y) if face == 'f' else (y, y + 1)
        v.box(x, by, z, x + w, by + 1, z + h, CARDBACK); v.box(x, fy, z, x + w, fy + 1, z + h, PAPER); v.box(x + 1, fy, z + 2, x + w - 1, fy + 1, z + h - 1, c)
    else:
        fx, bx = (x, x + 1) if face == 'l' else (x + 1, x)
        v.box(bx, y, z, bx + 1, y + w, z + h, CARDBACK); v.box(fx, y, z, fx + 1, y + w, z + h, PAPER); v.box(fx, y + 1, z + 2, fx + 1, y + w - 1, z + h - 1, c)


def cards_on_front(v, x, z, n, step=6, w=5, h=7, face='f', lim=None):
    """A row of small card pictures set into a face."""
    for i in range(n):
        rows = ['p' * w] + ['p' + 'c' * (w - 2) + 'p'] * (h - 3) + ['p' * w] * 2
        v.paint(face, x + i * step, z + h - 1, rows, {'p': PAPER, 'c': CARDS[i % 5]}, lim=lim)


def shelf(v, x0, y0, x1, y1, h, rows, fill='books', col=DARKW, seed=0, open_back=False):
    """A shelf unit, open to the front, with a back panel. fill: 'books', 'crates', 'boxes', a list of colors, or None."""
    r = random.Random(seed); dk = shade(rgb(col), -1)
    v.box(x0, y0, 0, x1, y1, h, col)
    rh = (h - 3) / rows
    for k in range(rows):
        z0 = int(round(2 + k * rh)); z1 = int(round(2 + (k + 1) * rh)) - 1
        v.box(x0 + 2, y0 + 1, z0, x1 - 2, y0 + 2, z1, dk)                       # the back panel, seen through the opening
        v.cut(x0 + 2, y0 + 2, z0, x1 - 2, y1, z1)
        if open_back: v.cut(x0 + 2, y0, z0, x1 - 2, y0 + 2, z1)
        if fill is None: continue
        x = x0 + 2
        while x < x1 - 4:
            if fill == 'crates':
                w = r.choice((6, 7, 8)); hh = z1 - z0 - 1; c = r.choice(('#b89058', '#9a7444', '#c8a468'))
            elif fill == 'boxes':
                w = r.choice((4, 5, 6)); hh = r.randint(max(2, (z1 - z0) // 2), z1 - z0 - 1); c = r.choice(('#d8d0c0', '#b89058', '#5a8ae8', '#c0392b', '#e8b230'))
            else:
                w = r.choice((2, 2, 3)); hh = r.randint(max(2, int((z1 - z0) * .6)), z1 - z0 - 1)
                c = r.choice(fill if isinstance(fill, (list, tuple)) else ('#b8482a', '#3a6ad0', '#e8b230', '#5aa85a', '#a05ae0', '#d8d0c0'))
            if x + w > x1 - 2: break
            v.box(x, y0 + 3, z0, x + w, y1 - 1, z0 + hh, c)
            x += w + (1 if fill in ('crates', 'boxes') else r.choice((0, 0, 1)))


def stool(v, cx, cy, col=RED, h=7):
    v.cyl(cx, cy, 1.2, 0, h - 2, DARKW); v.cyl(cx, cy, 3.2, h - 2, h, col)


def pot(v, cx, cy, r=4.2, h=7, col='#b8603a'):
    v.cyl(cx, cy, r, 0, h, col, taper=-.28); v.cyl(cx, cy, r + .6, h - 2, h, col); v.cyl(cx, cy, r - .9, h - 1, h, '#4a3426')


def lamp_shade(v, cx, cy, z, r=4.5, h=6, col='#f6dc8a'):
    v.cyl(cx, cy, r, z, z + h, col, glow=True, taper=.34); v.cyl(cx, cy, r, z, z + 1, '#d8a44a', glow=True); v.cyl(cx, cy, r * .66 - .6, z + h - 1, z + h, '#c89a44', glow=True)


# ------------------------------------------------------------------ the counter and what customers use
@fixture('town_hall', 4, 1, 40)
def _(v):
    table(v, 1, 3, 63, 13, 15, WOOD, skirt=True)
    v.box(2, 4, 9, 62, 12, 11, DARKW)                                           # the dark band round the body
    v.paint('f', 26, 8, ['rrrrrrrrrrrr', 'rrggggggggrr', 'rrggggggggrr', 'rrrrrrrrrrrr'], {'r': RED, 'g': BRASS})      # the shop's plate
    for x0 in (4, 24, 44):                                                        # staff side: open cubbies under the counter
        v.box(x0, 4, 2, x0 + 16, 5, 9, shade(rgb(DARKW), -1)); v.cut(x0, 4, 2, x0 + 16, 4, 9)
        v.cut(x0, 3, 2, x0 + 16, 5, 9); v.box(x0, 5, 2, x0 + 16, 6, 9, shade(rgb(DARKW), -1))
    v.box(6, 4, 2, 11, 5, 6, '#d8d0c0'); v.box(13, 4, 2, 17, 5, 5, '#5a8ae8'); v.box(27, 4, 2, 34, 5, 7, '#b89058'); v.box(47, 4, 2, 51, 5, 5, RED); v.box(53, 4, 2, 58, 5, 6, '#d8d0c0')
    # the till
    v.box(6, 5, 15, 17, 12, 20, BRASS); v.box(6, 5, 20, 17, 8, 24, BRASS); v.box(7, 8, 20, 16, 12, 21, shade(rgb(BRASS), -1))
    v.paint('f', 7, 23, ['kkkkkkkkk', 'kkkkkkkkk'], {'k': '#2a3a4a'}, lim=(5, 9))
    v.paint('t', 8, 9, ['d.d.d.d', '.......', 'd.d.d.d'], {'d': '#7a5a10'})
    v.paint('f', 7, 17, ['ddddddddd'], {'d': '#7a5a10'})
    v.paint('b', 49, 22, ['ddddddd', 'd.....d', 'ddddddd'], {'d': '#7a5a10'})
    for i in range(4): card_flat(v, 24 + i * 6, 6, 15, CARDS[i])
    v.cyl(54.5, 8.5, 3.2, 15, 16, DARKW); v.ell(54.5, 8.5, 16, 2.6, 2.6, 3.0, BRASS); v.box(54, 8, 19, 55, 9, 20, BRASS)      # the bell
    v.cyl(20, 9, 1.8, 15, 16, BRASS); v.box(20, 9, 16, 21, 10, 21, BRASS); v.box(17, 8, 21, 24, 11, 23, ('cloth_green', 3))    # 0.92.0: a banker's lamp, lit
    v.box(18, 9, 20, 23, 11, 21, ('light_warm', 2), glow=True)


@fixture('market_stall', 3, 1, 36)
def _(v):
    v.box(2, 3, 0, 46, 13, 10, DARKW); v.box(1, 2, 10, 47, 14, 12, DARKW)       # the base and its rim
    v.box(2, 3, 12, 46, 13, 19, GLASS); v.box(1, 2, 19, 47, 14, 20, DARKW); v.box(3, 4, 19, 45, 12, 20, GLASS)
    for x in (2, 23, 45):
        for y in (3, 12): v.box(x, y, 12, x + 1, y + 1, 19, DARKW)
    for face in 'fb':
        cards_on_front(v, 5, 13, 3, 6, 5, 6, face); cards_on_front(v, 26, 13, 3, 6, 5, 6, face)
    for i in range(6): v.paint('t', 5 + i * 7, 6, ['pppp', 'pccp', 'pccp', 'pppp'], {'p': PAPER, 'c': CARDS[i % 5]})
    v.paint('f', 4, 8, ['k' * 40] * 6, {'k': '#3a2a22'}); cards_on_front(v, 7, 3, 6, 6, 4, 5)
    v.paint('b', 4, 8, ['k' * 40, 'k' * 19 + 'ww' + 'k' * 19] + ['k' * 40] * 4, {'k': shade(rgb(DARKW), -1), 'w': BRASS})      # staff side: sliding doors
    v.paint('b', 23, 8, ['d'] * 6, {'d': '#3a2a22'})


@fixture('cottage', 2, 1, 40)
def _(v):
    for x0 in (2, 16):
        v.box(x0, 3, 0, x0 + 14, 13, 30, STEEL); v.box(x0, 3, 0, x0 + 14, 13, 2, shade(rgb(STEEL), -2))
        v.paint('f', x0 + 2, 27, ['v.v', '...', 'v.v', '...', 'v.v'], {'v': shade(rgb(STEEL), -2)}); v.paint('f', x0 + 8, 27, ['v.v', '...', 'v.v', '...', 'v.v'], {'v': shade(rgb(STEEL), -2)})
        v.paint('f', x0 + 6, 28, ['s'] * 26, {'s': shade(rgb(STEEL), -1)}); v.paint('f', x0 + 8, 15, ['b', 'b'], {'b': BRASS})
        v.paint('b', x0 + 1, 28, ['.' * 12, 's' * 12] + ['.' * 12] * 12 + ['s' * 12], {'s': shade(rgb(STEEL), -1)})


@fixture('storehouse', 3, 1, 46)
def _(v):
    shelf(v, 2, 3, 46, 13, 36, 3, 'crates', DARKW, 1)
    v.paint('b', 3, 33, ['s' * 40] + ['.' * 40] * 10 + ['s' * 40] + ['.' * 40] * 10 + ['s' * 40], {'s': shade(rgb(DARKW), -1)})


@fixture('hedge', 1, 1, 24)
def _(v):
    shelf(v, 0, 3, 16, 13, 14, 1, 'books', DARKW, 4)


@fixture('library', 4, 1, 48)
def _(v):
    shelf(v, 2, 3, 44, 13, 38, 3, 'books', DARKW, 7)
    v.paint('b', 3, 35, ['s' * 38] + ['.' * 38] * 11 + ['s' * 38] + ['.' * 38] * 11 + ['s' * 38], {'s': shade(rgb(DARKW), -1)})
    # the lectern
    v.box(51, 6, 0, 59, 12, 2, WOOD); v.box(54, 8, 2, 56, 10, 16, WOOD)
    for i in range(6): v.box(49, 5 + i, 16 + (5 - i) // 2, 61, 6 + i, 18 + (5 - i) // 2, WOOD)
    for i in range(1, 5): v.box(50, 5 + i, 18 + (5 - i) // 2, 60, 6 + i, 19 + (5 - i) // 2, PAPER)
    v.paint('t', 55, 6, ['k'] * 4, {'k': '#b8b0a0'})
    v.cyl(60, 6, 1.2, 21, 25, ('cloth_white', 4)); v.box(60, 6, 25, 61, 7, 27, ('fire', 5), glow=True)                         # 0.92.0: a candle on the lectern


@fixture('well', 1, 1, 48)
def _(v):
    v.box(3, 4, 0, 13, 12, 3, DARKW); v.box(4, 5, 3, 12, 11, 26, DARKW); v.box(3, 4, 26, 13, 12, 37, DARKW); v.box(4, 5, 37, 12, 11, 39, shade(rgb(DARKW), -1))
    v.paint('f', 4, 35, ['.wwwwww.', 'wwwwkwww', 'wwwwkwww', 'wwwwkwww', 'wwwkkkww', 'wwwwwwww', 'wwwwwwww', '.wwwwww.'], {'w': PAPER, 'k': '#2a2a32'})
    v.paint('f', 5, 23, ['gggggg'] + ['kkbkkk'] * 4 + ['kkkbkk'] * 4 + ['kkbbkk'] * 2 + ['kkbbkk'] + ['kkkkkk'] * 2 + ['gggggg'], {'g': BRASS, 'k': '#2a1c18', 'b': BRASS})
    v.paint('b', 5, 22, ['ssssss'] + ['s....s'] * 14 + ['ssssss'], {'s': shade(rgb(DARKW), -1)})


@fixture('mailbox', 1, 1, 34)
def _(v):
    # a letter box on a post: a round-topped red box with a brass slot and a flag at its side
    v.cyl(8, 8, 2.6, 0, 2, DARKW); v.cyl(8, 8, 1.2, 2, 14, WOOD)
    v.box(3, 5, 14, 13, 12, 21, '#b8443a'); v.cyl(8, 8.5, 5.0, 20, 24, '#b8443a', ry=3.5)
    v.box(5, 12, 17, 11, 13, 19, BRASS); v.box(13, 7, 15, 14, 9, 23, IRON); v.box(13, 7, 21, 15, 9, 24, '#e8c040')


@fixture('lamp', 1, 1, 40)
def _(v):
    v.cyl(8, 8, 3.2, 0, 2, SLATE); v.cyl(8, 8, 1.1, 2, 25, SLATE); lamp_shade(v, 8, 8, 25, 5.2, 7)


@fixture('brazier', 1, 1, 30)
def _(v):
    v.cyl(8, 8, 2.8, 0, 2, SLATE); v.cyl(8, 8, 1.1, 2, 15, SLATE); lamp_shade(v, 8, 8, 15, 4.6, 6)


@fixture('fountain', 3, 1, 40)
def _(v):
    v.box(2, 3, 0, 46, 13, 12, DARKW); v.box(1, 2, 12, 47, 14, 13, DARKW)
    v.box(3, 4, 13, 45, 12, 26, '#4aa8d8'); v.box(2, 3, 26, 46, 13, 27, SLATE); v.box(4, 5, 26, 44, 11, 27, '#8ad8f0')
    for x in (2, 45):
        for y in (3, 12): v.box(x, y, 13, x + 1, y + 1, 26, SLATE)
    fish = {'o': '#ff8a3a', 'r': '#e84a4a', 'y': '#ffe06a', 'g': '#3a9a5a', 's': '#e8d8a0', 'w': '#bfeaff'}
    for face in 'fb':
        v.paint(face, 3, 14, ['s' * 42, 's' * 42], fish)
        v.paint(face, 8, 22, ['oo.', 'ooo', 'oo.'], fish); v.paint(face, 21, 19, ['.rr', 'rrr', '.rr'], fish); v.paint(face, 32, 23, ['yy.', 'yyy'], fish)
        for gx in (6, 16, 28, 38, 41): v.paint(face, gx, 19 - gx % 3, ['g'] * (5 - gx % 3), fish)
        v.paint(face, 5, 25, ['w' * 38], fish)
    for face in 'fb': v.paint(face, 12, 9, ['k'] * 8, {'k': '#3a2a22'}, lim=(0, 16)); v.paint(face, 34, 9, ['k'] * 8, {'k': '#3a2a22'})
    v.paint('f', 22, 6, ['bb'], {'b': BRASS}); v.paint('f', 26, 6, ['bb'], {'b': BRASS})


@fixture('museum', 4, 1, 46)
def _(v):
    wall = '#6a2030'
    for x in (5, 30, 56): v.box(x, 5, 0, x + 3, 11, 6, DARKW)
    v.box(3, 6, 6, 61, 10, 34, wall); v.box(2, 5, 34, 62, 11, 36, BRASS)
    fr = ['ggggggggg'] + ['gpppppppg'] + ['gpcccccpg'] * 8 + ['gpppppppg'] * 2 + ['ggggggggg']
    for face in 'fb':
        for i in range(4): v.paint(face, 7 + i * 14, 31, fr, {'g': BRASS, 'p': PAPER, 'c': CARDS[(i + (2 if face == 'b' else 0)) % 5]})
    for i in range(4): v.box(9 + i * 14, 8, 36, 15 + i * 14, 12, 37, BRASS); v.box(10 + i * 14, 10, 35, 14 + i * 14, 12, 36, ('light_warm', 2), glow=True)      # 0.92.0: picture lamps
    for x in (7, 56): v.cyl(x + .5, 13.5, 1.1, 0, 9, BRASS); v.cyl(x + .5, 13.5, 2, 0, 1, BRASS)
    v.rod((7.5, 13.5, 7.5), (32, 13.5, 4.5), .8, RED); v.rod((32, 13.5, 4.5), (56.5, 13.5, 7.5), .8, RED)


def chair(v, cx, cy, back):
    """A small chair, its back on side `back` (l, r, b, f: away from the table)."""
    x0, y0 = int(cx - 2.5), int(cy - 2.5)
    for lx in (x0, x0 + 4):
        for ly in (y0, y0 + 4): v.box(lx, ly, 0, lx + 1, ly + 1, 5, DARKW)
    v.box(x0, y0, 5, x0 + 5, y0 + 5, 6, RED)
    if back == 'l': v.box(x0, y0, 6, x0 + 1, y0 + 5, 12, DARKW)
    elif back == 'r': v.box(x0 + 4, y0, 6, x0 + 5, y0 + 5, 12, DARKW)
    elif back == 'b': v.box(x0, y0, 6, x0 + 5, y0 + 1, 12, DARKW)
    else: v.box(x0, y0 + 4, 6, x0 + 5, y0 + 5, 9, DARKW)


@fixture('tavern', 4, 2, 30)
def _(v):
    """1.6.0: two square card tables on a rug, a chair on every side of each, so that from any side two players sit face to face across a
    table, in profile, with the cards between them in full view (the tournament seats, Town.seat_info, are the chairs at a table's left
    and right as it stands)."""
    v.box(1, 1, 0, 63, 31, 1, '#7a2a3a'); v.box(3, 3, 0, 61, 29, 1, '#963a48')
    for cx in (16, 48):
        table(v, cx - 6, 10, cx + 6, 22, 10, WOOD); v.box(cx - 5, 11, 10, cx + 5, 21, 11, FELT)
        card_flat(v, cx - 4, 13, 11, CARDS[0]); card_flat(v, cx + 1, 14, 11, CARDS[1]); card_flat(v, cx - 2, 18, 11, CARDS[3], 'x')
        v.cyl(cx + 3.5, 11.5, 1.0, 11, 14, ('cloth_white', 4)); v.box(cx + 3, 11, 14, cx + 4, 12, 16, ('fire', 5), glow=True)      # a candle on the table
        chair(v, cx - 12, 16, 'l'); chair(v, cx + 12, 16, 'r'); chair(v, cx, 5, 'b'); chair(v, cx, 27, 'f')


@fixture('lumber_camp', 3, 1, 34, 4)
def _(v, ph=0):
    d = UD[ph]                                                                     # the crowbar works at the lid
    table(v, 2, 3, 31, 13, 8, WOOD)
    crate = '#c8a468'; v.box(6, 4, 8, 20, 12, 18, crate, seam=('z', 4))
    fr = ['kkkkkkkkkkkkkk'] + ['k............k'] * 8 + ['kkkkkkkkkkkkkk']
    for face in 'fb': v.paint(face, 6 if face == 'f' else 48 - 20, 17, fr, {'k': '#9a7444'})
    v.paint('t', 6, 4, ['kkkkkkkkkkkkkk'] + ['k............k'] * 6 + ['kkkkkkkkkkkkkk'], {'k': '#9a7444'})
    v.rod((27, 8, 8.5), (20.5 + d, 8, 18.5 - d * .5), .8, IRON)                                # the crowbar, leaning on the crate
    v.box(34, 4, 0, 46, 12, 12, PALE, seam=('z', 3)); v.paint('f', 38, 8, ['rrrr', 'rrrr', 'rrrr'], {'r': RED})


@fixture('quarry', 3, 1, 34, 4)
def _(v, ph=0):
    d = (0, 1, 1, 0)[ph]                                                           # the scale pan dips under the stone
    v.box(2, 3, 0, 30, 13, 11, DARKW, seam=('x', 7)); v.cut(4, 5, 5, 28, 11, 11); v.box(4, 5, 4, 28, 11, 8, '#82828c')
    for i, (cx, cy, cz, r) in enumerate(((8, 8, 9, 3.4), (14, 7, 10.5, 3.8), (20, 8.5, 10, 3.5), (25, 8, 9, 3), (11, 9.5, 11, 2.6), (17, 9, 12, 2.8), (22, 7, 11.5, 2.4))):
        v.ell(cx, cy, cz, r, min(r, 3), r * .8, ('#9a9aa2', '#b4b4bc', '#8a8a94')[i % 3])
    table(v, 33, 4, 46, 12, 8, PALE)
    v.box(36, 6, 8, 43, 10, 9, BRASS); v.cyl(39.5, 8, .8, 9, 13 - d, BRASS); v.cyl(39.5, 8, 3, 13 - d, 14 - d, BRASS); v.ell(39.5, 8, 14.6 - d, 1.8, 1.8, 1.2, '#9a9aa2')


@fixture('master_press', 4, 2, 66)
def _(v):
    table(v, 4, 6, 60, 26, 14, WOOD, skirt=True); cards_on_front(v, 11, 3, 7, 6)
    v.box(13, 9, 14, 51, 23, 16, '#4a4a56'); v.box(20, 12, 16, 44, 20, 17, '#c89af0')
    for x in (8, 51): v.box(x, 12, 14, x + 5, 20, 44, SLATE)
    v.box(5, 11, 44, 59, 21, 49, SLATE); v.box(16, 11, 26, 48, 21, 30, IRON)
    v.cyl(32, 16, 2, 30, 52, BRASS); v.box(18, 15, 50, 46, 17, 52, BRASS); v.ell(18, 16, 51, 2.2, 2.2, 2.2, BRASS); v.ell(46, 16, 51, 2.2, 2.2, 2.2, BRASS)
    v.ell(32, 16, 54.5, 3.2, 3.2, 3.2, '#7a4ad0'); v.paint('f', 31, 56, ['w'], {'w': '#d8c0ff'})
    v.paint('b', 8, 9, ['s' * 48], {'s': shade(rgb(WOOD), -1)})


@fixture('foil_stamp', 3, 1, 40)
def _(v):
    table(v, 2, 3, 46, 13, 11, DARKW)
    v.box(4, 5, 11, 22, 12, 13, SLATE)
    for x in (5, 19): v.box(x, 6, 13, x + 2, 11, 22, SLATE)
    v.box(5, 6, 22, 21, 11, 24, SLATE); v.box(10, 7, 17, 16, 10, 22, IRON); v.box(9, 7, 13, 17, 10, 14, '#ffe06a')
    v.rod((13, 8.5, 24.5), (26, 8.5, 29), .9, BRASS); v.ell(27, 8.5, 29.5, 1.8, 1.8, 1.8, RED)
    v.box(27, 6, 11, 35, 11, 14, '#6a2a2a'); v.box(28, 7, 14, 34, 10, 15, '#ffd84a')
    card_flat(v, 37, 6, 11, '#ffd84a'); card_flat(v, 42, 6, 11, '#ffe89a')


@fixture('holo_printer', 3, 2, 50)
def _(v):
    body = '#8a8a96'
    v.box(4, 6, 0, 44, 26, 34, body); v.box(3, 5, 34, 45, 27, 36, SLATE); v.box(4, 6, 0, 44, 26, 2, SLATE)
    rb = ['#ff7a7a', '#ffb86a', '#fff07a', '#8af08a', '#7ab8ff', '#c88aff']
    v.paint('f', 9, 31, ['k' * 30] * 12, {'k': '#2a2a34'})
    for j in range(10):
        for i in range(28): v.paint('f', 10 + i, 30 - j, ['c'], {'c': rb[((i + j) // 4) % 6]}, glow=True)
    for z in (16, 12): v.paint('f', 8, z, ['k' * 32, 'l' * 32], {'k': '#3a3a46', 'l': '#b4b4c0'})
    v.box(10, 26, 6, 38, 30, 8, '#b4b4c0'); card_flat(v, 22, 26, 8, '#c88aff', 'x')
    v.paint('f', 40, 17, ['bb', 'bb'], {'b': BRASS})
    for face in 'lr':
        for z in (28, 25, 22, 19): v.paint(face, 5, z, ['k' * 10], {'k': '#5a5a66'})
    v.paint('b', 8, 30, ['k' * 12] * 1 + ['k..........k'] * 8 + ['k' * 12], {'k': '#5a5a66'}); v.paint('b', 26, 28, ['kkkkkkkk', '........', 'kkkkkkkk', '........', 'kkkkkkkk'], {'k': '#5a5a66'})
    v.box(12, 9, 36, 36, 22, 37, '#d8d8e0'); v.box(14, 10, 37, 34, 21, 39, '#bfe8ff'); v.paint('t', 16, 12, ['w' * 6], {'w': '#ffffff'})


@fixture('grading_desk', 3, 1, 40)
def _(v):
    table(v, 2, 3, 46, 13, 12, WOOD, skirt=True); cards_on_front(v, 6, 2, 4, 6)
    for x0 in (26, 36): v.paint('f', x0, 8, ['dddddddd', 'd......d', 'd..bb..d', 'd......d', 'dddddddd'], {'d': shade(rgb(WOOD), -1), 'b': BRASS})
    v.paint('b', 3, 8, ['d' * 42], {'d': shade(rgb(WOOD), -1)}); v.box(16, 3, 0, 32, 6, 9, shade(rgb(WOOD), -2)); v.cut(16, 3, 0, 32, 5, 9)      # knee room on the sitting side
    v.cyl(8.5, 8, 2.2, 12, 13, BRASS); v.cyl(8.5, 8, .8, 13, 20, BRASS); v.box(4, 6, 20, 13, 10, 22, '#2f7a4a'); v.box(5, 7, 19, 12, 10, 20, '#f6dc8a', glow=True)
    v.cyl(22, 8, 1.6, 12, 13, IRON); v.rod((22, 8, 13), (24, 8, 19), .7, IRON); v.ell(26, 8, 21.5, 3.6, 1.2, 3.6, IRON); v.ell(26, 8, 21.5, 2.5, 1.3, 2.5, GLASS)
    v.box(34, 5, 12, 42, 11, 18, '#bcdcf0', seam=('z', 2)); v.paint('t', 36, 6, ['pppp', 'pccp', 'pccp', 'pppp'], {'p': PAPER, 'c': '#9a5ae0'})


# ------------------------------------------------------------------ the production line: every model of every station is its own machine
PINE, ROPE, STONE, MARBLE, INKY = '#c8a468', '#b9a06a', '#9a968c', '#e4e0d8', '#2a2a3a'
CAST, STEELD, BRIGHT, GREEN, NAVY, PULP = '#4e4c58', '#5c6270', '#aab2c0', '#2f5a48', '#2a3450', '#f0ece0'


def xcyl(v, x0, x1, cy, cz, r, col):
    """A cylinder lying along x: rollers, axles, wheels seen edge on from the front (lit round, 0.92.0)."""
    v.xcyl(x0, x1, cy, cz, r, col)


def ycyl(v, y0, y1, cx, cz, r, col):
    """A cylinder lying along y: its round end faces the viewer."""
    v.ycyl(y0, y1, cx, cz, r, col)


def wheel(v, y0, y1, cx, cz, r, rim, hub=BRASS, spokes=True, turn=0.0, col=None):
    """A spoked wheel facing the viewer: a rim, four spokes and a hub, on an axle that runs back into the machine. turn is how far round it has gone."""
    X, Y, Z = v._grid(); d2 = (X - cx) ** 2 + (Z - cz) ** 2; sl = (Y >= y0) & (Y < y1)
    v._set((d2 <= r * r) & (d2 >= (r - 2) ** 2) & sl, rim)
    if spokes:
        for a in (turn, turn + np.pi / 2):
            v._set((d2 < (r - 1.5) ** 2) & (np.abs((X - cx) * np.sin(a) - (Z - cz) * np.cos(a)) < .8) & sl, col or rim)
    v._set((d2 <= 2.2 ** 2) & sl, hub)


def pots(v, y=9):
    for cx, c in ((4, '#3a2a6a'), (28, '#2a4a8a')): v.cyl(cx, y, 2, 0, 5, c); v.cyl(cx, y, 1, 5, 7, '#d8d0c0')


# ------------------------------------------------------------------ 0.88.0: working machines. Each goes through one whole stroke of its work across its frames, big enough to read in the shop
def seq(ph, *vals):
    """The value for this frame, from one value per frame (the list wraps)."""
    return vals[ph % len(vals)]


def turn_mark(v, y, cx, cz, r, a, col, w=.7):
    """A spoke across the round end of a roller or wheel that faces the viewer, at angle a: shows it turning."""
    v.rod((cx, y, cz), (cx + np.cos(a) * r, y, cz + np.sin(a) * r), w, col)


def roll_mark(v, x0, x1, cy, cz, r, a, col):
    """A band of ink on a roller lying along x, at angle a round it: carried round as the roller turns."""
    y, z = cy + np.cos(a) * r, cz + np.sin(a) * r
    v.box(x0, int(y), int(z), x1, int(y) + 1, int(z) + 1, col)


def tilt_slab(v, x0, x1, y0, y1, zc, slope, col, th=1):
    """A thin flat thing tipped about its middle, rising to the right by `slope` px for each px across."""
    xm = (x0 + x1) / 2
    for x in range(int(x0), int(x1)): z = round(zc + (x + .5 - xm) * slope); v.box(x, y0, z, x + 1, y1, z + th, col)


def prints(v, x0, y0, z, cols=3, rows=1, w=3, d=3, gap=1, frm=-99):
    """Cards printed on a sheet lying flat with its top at z: a grid of colored blocks. Only those from x = frm rightward (the part already printed)."""
    for j in range(rows):
        for i in range(cols):
            x = x0 + i * (w + gap)
            if x >= frm: v.box(x, y0 + j * (d + gap), z - 1, x + w, y0 + j * (d + gap) + d, z, CARDS[(i + j * 2) % 5])


@fixture('imbue_altar', 2, 1, 56, 8)
def _(v, ph=0):
    """1.0.3: the Imbuing Altar, where essence goes into blank paper. A stepped slate plinth with a pale marble pillar bound in brass; on it a
    brass bowl brimming with glowing essence. Two brass arms curl up out of the bowl, each tipped with a crystal, and between them a blank card
    floats over the light, turning gently, while motes of essence rise round it. A stack of blank cards waits on the step to the left, and a
    jar of sealed essence to the right. It is never still: the card bobs and the motes climb on every frame."""
    MAR, MAR_D, LIQ, LIQ_HI, CRY = '#e4e0d8', '#9a968c', '#c88aff', '#f0d8ff', '#bfe8ff'
    v.box(1, 2, 0, 31, 15, 3, SLATE); v.box(3, 3, 3, 29, 14, 6, '#4a4a56')                        # the stepped plinth
    v.box(2, 2, 2, 30, 15, 3, '#5a5a66')
    v.paint('f', 4, 5, ['c' * 24], {'c': LIQ}, glow=True)                                         # a seam of essence light round the upper step
    v.box(10, 5, 6, 22, 12, 19, '#3a3844')                                                       # the pillar, dark stone, bound in brass
    for z in (6, 18): v.box(9, 4, z, 23, 13, z + 1, BRASS)
    v.paint('f', 13, 15, ['.cc.', 'c..c', 'c..c', '.cc.'], {'c': LIQ}, glow=True)                 # a ring of essence light set in its face
    v.cyl(16, 8.5, 5.6, 19, 21, '#7a5a10'); v.cyl(16, 8.5, 5.4, 21, 22, BRASS)                 # the bowl
    v.cyl(16, 8.5, 4.4, 21.5, 22.3, LIQ, glow=True); v.cyl(16, 8.5, 2.0, 22, 22.6, LIQ_HI, glow=True)
    for sx in (-1, 1):                                                                          # the two arms, curling up and in, crystal-tipped
        x0 = 16 + sx * 6.0; x1 = 16 + sx * 8.0; x2 = 16 + sx * 6.0
        v.rod((x0, 8.5, 21), (x1, 8.5, 31), 0.75, BRASS); v.rod((x1, 8.5, 31), (x2, 8.5, 41), 0.75, BRASS)
        v.ell(x2, 8.5, 42.5, 1.7, 1.7, 2.4, CRY, glow=True)
    bob = seq(ph, 0, 1, 2, 2, 1, 0, -1, -1)
    z0 = 28 + bob                                                                               # the blank card floating over the light, its face to you
    v.box(13, 8, z0, 20, 9, z0 + 10, CARDBACK); v.box(13, 9, z0, 20, 10, z0 + 10, LIQ_HI, glow=True); v.box(14, 9, z0 + 1, 19, 10, z0 + 9, '#f6f0e0')
    glow_rows = [['.....', '..c..', '.ccc.', '..c..', '.....'], ['.....', '.ccc.', '.ccc.', '.ccc.', '.....'], ['..c..', '.ccc.', 'ccccc', '.ccc.', '..c..'], ['.....', '.ccc.', '.ccc.', '.ccc.', '.....']][ph % 4]
    v.paint('f', 14, z0 + 7, glow_rows, {'c': LIQ}, glow=True)
    for i in range(8):                                                                          # motes of essence rising from the bowl
        k = (ph + i * 3) % 8; z = 23 + k * 2.6; x = 16 + (-4, 3, -2, 5, 1, -6, 6, 0)[i] + (0.6 if k % 2 else -0.6); y = 8.5 + (-1, 1, 0, -1, 1, 0, 0, 1)[i]
        if 24 <= z < 45: v.box(x, y, z, x + 1, y + 1, z + 1, LIQ_HI if i % 2 else CRY, glow=True)
    for j in range(3): v.box(4, 5 + j * 0.0, 6 + j, 8, 11, 7 + j, PAPER)                            # blank cards waiting on the step
    v.box(5, 6, 9, 7, 10, 9.5, '#d8d0c0')
    v.cyl(26.5, 8.5, 2.2, 6, 12, GLASS); v.cyl(26.5, 8.5, 2.4, 12, 13, BRASS)                    # a jar of sealed essence
    for k_, (zz, cc) in enumerate(((7.5, '#6ab8ff'), (9.5, '#8ae0a0'), (11, '#ffd24a'))): v.ell(26.5 + (k_ - 1) * 0.6, 8.5, zz, 1.1, 1.1, 1.0, cc, glow=True)


@fixture('card_cutter@2', 2, 1, 28, 8)
def _(v, ph=0):
    """REFERENCE: a board shear: a cutting board on a table, a steel rule along its back edge, a long blade hinged at one corner with a grip at the free end. Working (0.88.0): the blade swings right down through the sheet and back up, and the cut card is slid across to the pile."""
    for (x, y) in ((2, 2), (28, 2), (2, 12), (28, 12)): v.box(x, y, 0, x + 2, y + 2, 10, DARKW)   # a table
    v.box(1, 1, 10, 31, 15, 12, WOOD)
    v.box(4, 3, 12, 22, 13, 13, '#3f7a5a')                                       # the green cutting board
    v.box(4, 12, 13, 22, 13, 14, '#c8ccd4')                                      # a steel rule along its back edge
    cut = 3 <= ph <= 6
    v.box(9, 5, 13, 14 if cut else 18, 11, 14, PAPER); prints(v, 10, 6, 14, cols=2 if cut else 3, w=3, d=4, gap=1, frm=0)   # the printed sheet, a card shorter once cut
    tip = seq(ph, 23, 20, 16, 14, 15, 18, 21, 23)
    v.rod((22, 12, 13), (7, 4, tip), .8, IRON); v.box(5, 3, tip - 1, 9, 5, tip + 2, DARKW)          # the blade on its hinge, and its grip
    if cut:
        cx, cz = seq(ph - 3, (14, 13), (18, 15), (21, 17), (24, 17))                         # the cut card slid over to the pile
        v.box(cx, 5, cz, cx + 4, 11, cz + 1, PAPER); v.box(cx + 1, 6, cz, cx + 3, 10, cz + 1, CARDS[2])
    v.box(24, 4, 12, 29, 11, 16, PAPER); v.box(24, 4, 16, 29, 11, 17, '#3b5c8a') # cut cards, stacked, backs up


@fixture('card_press@2', 3, 2, 56, 8)
def _(v, ph=0):
    """REFERENCE: an iron hand press: two iron cheeks and a head on a bench, a screw down through the head driving the platen, turned by a T-bar. Working (0.88.0): the bar is swung, the platen screws right down on the sheet and up again, and the printed sheet is run out to the side."""
    d = seq(ph, 0, 2, 4, 6, 6, 4, 2, 0)
    table(v, 4, 6, 44, 26, 14, WOOD, skirt=True); cards_on_front(v, 9, 3, 5, 6)
    v.box(13, 9, 14, 35, 23, 16, '#4a4a56')
    sx = seq(ph, 0, 0, 0, 0, 0, 0, 5, 9)
    v.box(16 + sx, 12, 16, 32 + sx, 20, 17, PAPER)
    if ph >= 3: prints(v, 17 + sx, 13, 17, cols=3, rows=2, w=4, d=2, gap=1, frm=0)
    for x in (9, 36): v.box(x, 13, 14, x + 3, 19, 38, SLATE)
    v.box(7, 12, 36, 41, 20, 40, SLATE); v.box(15, 11, 24 - d, 33, 21, 27 - d, IRON)
    a = d * .16; ex, ey = np.cos(a) * 10, np.sin(a) * 10
    v.cyl(24, 16, 1.6, 27 - d, 44, BRASS); v.rod((24 - ex, 16 - ey, 45), (24 + ex, 16 + ey, 45), 1, BRASS)
    v.ell(24 - ex, 16 - ey, 45, 1.8, 1.8, 1.8, BRASS); v.ell(24 + ex, 16 + ey, 45, 1.8, 1.8, 1.8, BRASS)
    v.paint('b', 8, 9, ['s' * 32], {'s': shade(rgb(WOOD), -1)})


@fixture('paper_mill@2', 3, 2, 44, 8)
def _(v, ph=0):
    """REFERENCE: an oak vat bound with iron hoops, full of pulp, and a drying horse beside it with sheets hung over both rails. Working (0.88.0): a paddle goes round the vat, the pulp turning and rippling behind it."""
    v.cyl(15, 16, 11.5, 0, 13, WOOD); v.cyl(15, 16, 11.9, 3, 4, IRON); v.cyl(15, 16, 11.9, 9, 10, IRON); v.cyl(15, 16, 10, 12, 13, '#f0ece0')
    a = ph * np.pi / 4; X, Y, Z = v._grid(); th = np.arctan2(Y - 16, X - 15); rr = np.hypot(X - 15, Y - 16)
    v.m[((((th - a) * 3 / np.pi) % 2 < .5) & (rr > 3) & (rr < 9.2)) & (Z.astype(int) == 12) & v.on] = mid('#dcd6c6')   # the pulp swirls round after the paddle
    px, py = 15 + np.cos(a) * 5.5, 16 + np.sin(a) * 4.5
    v.m[(np.hypot(X - px, Y - py) < 2.6) & (np.hypot(X - px, Y - py) > 1.6) & (Z.astype(int) == 12) & v.on] = mid('#c8c0ae')
    v.rod((px, py, 12), (15 + np.cos(a) * 8, 16 + np.sin(a) * 6.5, 26), .9, DARKW); v.box(px - 1, py - 1, 12, px + 1, py + 1, 13, DARKW)   # the paddle
    for x in (30, 43):                                                           # the drying horse: two rails, sheets over both
        for y in (11, 20): v.box(x, y, 0, x + 2, y + 2, 26, DARKW)
        v.box(x, 11, 12, x + 2, 22, 14, DARKW)
    for y in (11, 20): v.box(30, y, 24, 45, y + 2, 26, DARKW)
    for x0, drop in ((33, 9), (38, 12)):
        v.box(x0, 10, 26, x0 + 4, 23, 27, PAPER); v.box(x0, 22, 26 - drop, x0 + 4, 23, 27, PAPER); v.box(x0, 10, 26 - drop + 2, x0 + 4, 11, 27, PAPER)


def fire_rows(ph, hot=0.0):
    """Two rows of flame for a firebox mouth, different every frame; hot: the bellows have just blown, more of it yellow."""
    r = random.Random(ph * 13 + 5); out = []
    for j, w in enumerate(((5, 3 + 5 * hot, 3 - 2.6 * hot), (5, 4 + 5 * hot, .3))):
        out.append(''.join(r.choices('oy.', weights=w)[0] for _ in range(14)))
    return out


def stove(v, ph, smelt=False):
    """The Staff Kitchen's range, or the same range built up as a smelter: a crucible in place of the pot, bellows on the side bench blowing the fire, bars cooling on the top. Working (0.88.0): the fire flickers and the ladle (in the smelter, the stirring bar) goes round the pot; the smelter's bellows are worked, and the fire flares as they blow."""
    gap = seq(ph, 6, 4, 1, 0, 1, 3, 5, 6) if smelt else 0                                        # the bellows: open, squeezed shut, open again
    hot = (1.0 if gap <= 1 else .4) if smelt else 0.0
    v.box(3, 3, 0, 29, 13, 15, '#3a3a44'); v.box(2, 2, 15, 30, 14, 17, '#50505c')
    v.paint('f', 8, 10, ['kkkkkkkkkkkkkkkk'] + ['kooyooykkoyookyk'] + ['koyyoyoyyoyyoyok'] + ['kkkkkkkkkkkkkkkk'], {'k': '#1e1e24'}); v.paint('f', 9, 9, fire_rows(ph, hot), {'o': '#ff6a20', 'y': '#ffb040'} if smelt else {'o': '#ff7a2a', 'y': '#ffd04a'}, glow=True)      # the fire flickers
    v.paint('f', 5, 13, ['b' * 22], {'b': '#6a6a76'}); v.paint('b', 4, 12, ['b' * 24], {'b': '#50505c'})
    v.cyl(11, 8, 4.2, 17, 22, IRON); v.cyl(11, 8, 3.4, 21, 22, '#ff8a30' if smelt else '#d8a050', glow=smelt); v.box(6, 7, 19, 7, 9, 21, IRON); v.box(15, 7, 19, 16, 9, 21, IRON)
    a = ph * np.pi / 4; v.box(11 - np.cos(a) * 1.8, 8 - np.sin(a) * 1.4, 21, 12 - np.cos(a) * 1.8, 9 - np.sin(a) * 1.4, 22, '#f0c878' if not smelt else '#ffc860', glow=smelt)   # the surface turned by the ladle
    v.rod((11 + np.cos(a) * 2, 8 + np.sin(a) * 1.5, 21.5), (11 + np.cos(a) * 4.6, 8 + np.sin(a) * 3.4, 28), .7, '#b4b4c0' if not smelt else IRON)   # the ladle, or the stirring bar
    v.cyl(24, 6, 2.2, 17, 36, SLATE); v.cyl(24, 6, 3, 36, 38, SLATE)
    table(v, 33, 4, 46, 12, 10, PALE)
    if not smelt:
        v.ell(37.5, 8, 11.5, 3, 2.2, 2, '#d8a050'); v.ell(43, 8, 11.3, 1.6, 1.6, 1.6, '#e84a4a')
        return
    for y in (5, 9): v.box(17, y, 17, 21, y + 3, 18, '#aab4c4')                                   # bars cooling on the top
    v.box(35, 5, 10, 45, 11, 11, DARKW)                                                          # the bellows: bottom board, leather, top board hinged at the nozzle
    for x in range(35, 45):
        hz = 11 + gap * (x - 35) / 10.0
        if hz > 11: v.box(x, 6, 11, x + 1, 10, round(hz), '#5e4a3e', seam=('z', 2), dark=.8)   # leather (a brown the sturdier models leave unedged)
    tilt_slab(v, 35, 45, 5, 11, 11 + gap / 2.0, gap / 10.0, DARKW)
    v.rod((44, 8, 12 + gap), (46, 8, 18 + gap), .8, DARKW); v.ell(46, 8, 18.5 + gap, 1.3, 1.3, 1.3, PALE)   # its handle
    v.rod((35, 8, 11), (29.5, 8, 11), .8, IRON)                                                    # the nozzle, into the side of the firebox


def racks(v, ph, scrape=False):
    """Three tiers of racks, stepping up toward the back. Grow Racks: plants on them, leaves stirring. Tannery: the same racks with hides on them, and a two-handled scraper worked over the front tier (0.88.0)."""
    for k, (y0, top) in enumerate(((4, 24), (12, 15), (20, 6))):
        table(v, 2, y0, 46, y0 + 9, top, DARKW, thick=2)
        v.box(4, y0 + 1, top, 44, y0 + 8, top + 2, '#8a6a44'); v.box(5, y0 + 2, top + 1, 43, y0 + 7, top + 2, '#4a3426')
        for i in range(5):
            cx = 9 + i * 7.5 + (k % 2) * 1.5; g = ('#3a8a4a', '#4aa85a', '#2f7a44')[(i + k) % 3]
            v.cyl(cx, y0 + 4.5, .7, top + 2, top + 4, '#2f6a3a'); v.ell(cx, y0 + 4.5, top + 5.5, 2.8, 2.4, 2.6, g)
            if (i + k) % 2 == 0: v.box(cx + 1, y0 + 5, top + 6, cx + 2, y0 + 6, top + 7, '#e84a5a'); v.box(cx - 2, y0 + 5, top + 4, cx - 1, y0 + 6, top + 5, '#e84a5a')
        v.speck(k + 3 + (0 if scrape else ph * 7), ['#6ac86a'], 4, y0, top + 3, 44, y0 + 9, top + 9, .16)      # leaves stirring
    if scrape:
        sx, sy, sz = seq(ph, (14, 21, 14), (14, 24, 14), (14, 27, 14), (18, 22, 18), (24, 21, 14), (24, 24, 14), (24, 27, 14), (19, 22, 18))   # pulled toward the worker down one hide, lifted, the next
        v.box(sx - 3, sy, sz, sx + 3, sy + 1, sz + 1, '#e0e4ec'); v.box(sx - 3, sy + 1, sz, sx + 3, sy + 2, sz + 1, '#9aa0ac')   # the blade, held across
        for ex in (sx - 3.5, sx + 3.5): v.rod((ex, sy + 1, sz + .5), (ex + (1 if ex > sx else -1), sy + 3, sz + 3), .7, WOOD)   # its two handles
        if sz == 14 and sy > 21:
            for i in range(3): v.box(sx - 2 + i * 2, sy - 1 - i % 2, 14, sx - 1 + i * 2, sy - i % 2, 15, '#f0e0b8')   # scrapings left behind it


@fixture('farm', 3, 2, 44, 4)
def _(v, ph=0): racks(v, ph)


@fixture('paper_mill', 3, 2, 30, 8)
def _(v, ph=0):
    """REFERENCE: a cooper's wash tub, low and wide, bound with two hoops of rope; the hand mold lying across it; one sheet pegged on a line between two posts. Working (0.88.0): the mould is dipped into the pulp, lifted out with a wet sheet on it and rocked level, the pulp rings out where it went in, and the sheet on the line sways."""
    v.cyl(14, 17, 10, 0, 8, PINE); v.cyl(14, 17, 10.4, 2, 3, ROPE); v.cyl(14, 17, 10.4, 5, 6, ROPE); v.cyl(14, 17, 8.6, 7, 8, PULP); v.speck(2 + ph, ['#dcd6c6'], 4, 8, 7, 24, 26, 8, .2)
    if ph in (2, 3, 4):                                                                          # rings in the pulp where the mould went in
        r = (3, 5, 7)[ph - 2]; X, Y, Z = v._grid(); dd = np.sqrt(((X - 14) / r) ** 2 + ((Y - 17) / (r * .8)) ** 2)
        v.m[(np.abs(dd - 1) < .16) & (Z.astype(int) == 7) & v.on] = mid('#c8c0ae')
    zc, sl, wet = seq(ph, (8, 0, 0), (11, .3, 0), (4, 0, 0), (7, 0, 1), (11, 0, 1), (11, .25, 1), (11, -.25, 1), (10, 0, 1))
    tilt_slab(v, 8, 20, 13, 21, zc, sl, DARKW); tilt_slab(v, 9, 19, 14, 20, zc, sl, PULP if wet else '#d9c79a')   # the mould, wire side up; a wet sheet on it once dipped
    if ph == 4:
        for x, y in ((9, 21), (14, 21), (19, 20)): v.box(x, y, 8, x + 1, y + 1, 10, '#e8e2d2')   # drips
    for x in (32, 44): v.box(x, 15, 0, x + 2, 17, 22, DARKW)
    o = seq(ph, 0, 1, 1, 0, -1, -1, 0, 0)
    v.rod((33, 16, 21), (45, 16, 21), .7, ROPE); v.box(36, 15, 16, 42, 17, 21, PAPER); v.box(36 + o, 15, 11, 42 + o, 17, 16, PAPER)


@fixture('paper_mill@3', 3, 2, 44, 8)
def _(v, ph=0):
    """REFERENCE: a stamping mill. Rags are beaten in a stone trough by three upright timber stampers shod with iron, lifted in turn by cams on a shaft; a timber frame guides them. The vat stands beside it. Working (0.88.0): the stampers are lifted slowly one after another and drop hard into the trough, throwing up pulp."""
    v.cyl(11, 18, 9, 0, 13, WOOD); v.cyl(11, 18, 9.4, 3, 4, IRON); v.cyl(11, 18, 9.4, 9, 10, IRON); v.cyl(11, 18, 7.6, 12, 13, PULP); v.speck(2, ['#dcd6c6'], 3, 10, 12, 19, 26, 13, .2)
    v.box(23, 10, 0, 47, 24, 8, STONE); v.cut(25, 12, 5, 45, 22, 8); v.box(25, 12, 4, 45, 22, 5, '#d8d2c0')      # the trough, rag mash in the bottom of it
    for x in (23, 45): v.box(x, 15, 8, x + 2, 19, 40, DARKW)
    v.box(23, 15, 37, 47, 19, 40, DARKW); v.box(23, 16, 22, 47, 18, 24, DARKW)                  # head beam and guide rail
    LIFT = (0, 3, 6, 9, 9, 0, 0, 0)                                                              # up slowly on the cam, down at once
    for i, x in enumerate((28, 33, 38)):
        k = (ph + i * 3) % 8; z0 = 5 + LIFT[k]
        v.box(x, 16, z0, x + 3, 19, z0 + 24, WOOD); v.box(x, 16, z0, x + 3, 19, z0 + 3, IRON); v.box(x + 1, 13, z0 + 11, x + 2, 16, z0 + 14, IRON)   # stamper, its iron shoe, the cam that lifts it
        if k == 5:
            for sx, sy in ((x - 1, 14), (x + 3, 20), (x + 1, 13), (x + 4, 15)): v.box(sx, sy, 8, sx + 1, sy + 1, 9 + (sx + sy) % 2, PULP)   # pulp thrown up by the blow
    v.rod((22, 14, 18), (47, 14, 18), 1.4, DARKW)


@fixture('paper_mill@4', 3, 2, 34, 8)
def _(v, ph=0):
    """REFERENCE: a Hollander beater. An oval iron tub with a wall down its middle, so the pulp runs round like a racetrack; over the near channel a hooded roll beats it, driven by a big spoked wheel on the roll's axle. Working (0.88.0): the wheel turns and the pulp runs round the tub."""
    v.cyl(24, 15, 21, 0, 12, CAST, ry=12); v.cyl(24, 15, 21, 11, 12, BRASS, ry=12); v.cyl(24, 15, 19.4, 11, 12, PULP, ry=10.4); v.speck(3, ['#e4dece'], 4, 4, 11, 44, 27, 12, .12)
    X, Y, Z = v._grid(); th = np.arctan2((Y - 15) / 10.4, (X - 24) / 19.4); el = ((Y - 15) / 10.4) ** 2 + ((X - 24) / 19.4) ** 2
    v.m[((((th / (2 * np.pi)) * 24 + ph * .75) % 3 < .9) & (el < .8) & (Z.astype(int) == 11) & v.on) & (v.m == mid('#e4dece'))] = mid('#cfc8b4')   # streaks carried round the race
    v.cyl(24, 15, 21.3, 3, 4, '#3a3844', ry=12.3)
    v.box(11, 14, 12, 37, 16, 14, CAST)                                                       # the midfeather
    ycyl(v, 16, 26, 24, 12, 7, '#5a5866'); v.cut(16, 16, 0, 32, 26, 11); v.cyl(24, 15, 21, 0, 11, CAST, ry=12)        # the hood over the roll (what dipped below the rim is put back as tub)
    v.cyl(24, 15, 21.3, 3, 4, '#3a3844', ry=12.3)
    ycyl(v, 19, 22, 24, 12, 7.3, BRASS)
    ycyl(v, 26, 29, 24, 12, 1.3, BRIGHT); wheel(v, 29, 31, 24, 12, 9, '#3a3844', turn=ph * np.pi / 8, col='#6a6876')


@fixture('paper_mill@5', 3, 2, 40, 6)
def _(v, ph=0):
    """REFERENCE: a Fourdrinier machine. A head box pours pulp on to an endless wire belt carried on a long frame; the wet web passes between a pair of press rolls and winds on to a reel at the far end. Steel, with brass fittings. Working (0.88.0): the wire and the web run, the press rolls and the reel turn."""
    for x in (7, 26):
        for y in (8, 24): v.box(x, y, 0, x + 2, y + 2, 12, STEELD)
    v.box(5, 8, 12, 30, 26, 14, STEELD); v.box(5, 10, 13, 30, 24, 15, '#c9c2a8', seam=('x', 3, ph)); v.box(6, 11, 15, 22, 23, 16, PULP, seam=('x', 6, ph * 2), dark=.93)      # the frame, the wire, the wet sheet forming on it
    v.box(0, 7, 0, 6, 27, 26, '#7c8494'); v.box(0, 7, 21, 6, 27, 23, BRASS); v.box(1, 9, 25, 5, 25, 26, PULP); v.box(6, 10, 15, 8, 24, 18, '#7c8494')   # the head box and its lip
    v.paint('f', 2, 16, ['bbb', 'bwb', 'bbb'], {'b': BRASS, 'w': '#f6f0e0'})
    for y in (7, 25): v.box(30, y, 0, 38, y + 2, 28, STEELD)                                   # the press: two cheeks, two rolls
    ycyl(v, 9, 25, 34, 13, 4, '#6a6a76'); ycyl(v, 9, 25, 34, 21, 4, BRIGHT); v.box(32, 7, 28, 36, 27, 30, BRASS)
    v.box(22, 11, 15, 31, 23, 16, PAPER, seam=('x', 3, ph), dark=.93); v.box(37, 11, 15, 42, 23, 16, PAPER, seam=('x', 3, ph), dark=.93)                 # the web, in and out of the nip
    for y in (8, 24): v.box(42, y, 0, 44, y + 2, 13, STEELD)
    ycyl(v, 8, 26, 43, 12, 1, BRIGHT); ycyl(v, 10, 24, 43, 12, 4.6, PAPER)                     # the reel
    a = ph * np.pi / 3; v.box(43 + np.cos(a) * 3.4 - .5, 10, 12 + np.sin(a) * 3.4 - .5, 43 + np.cos(a) * 3.4 + .5, 24, 12 + np.sin(a) * 3.4 + .5, '#d8cdb0')   # the tail of the sheet on the reel, going round
    v.rod((34 + np.cos(-a) * 3, 25.5, 13 + np.sin(-a) * 3), (34 - np.cos(-a) * 3, 25.5, 13 - np.sin(-a) * 3), .5, '#3a3a46')   # the cheeks hide the rolls' ends: a mark on the outer cheek shows the bottom roll turning


@fixture('ink_vat', 2, 1, 26, 8)
def _(v, ph=0):
    """REFERENCE: an apothecary's mortar: a heavy stone bowl, narrower at the foot, the pestle standing in it; set on a low stool, jars of ground color beside it. Working (0.88.0): the pestle is ground round the bowl, the ink turning behind it."""
    table(v, 8, 3, 24, 14, 8, PINE); v.cyl(16, 8.5, 5.6, 8, 14, STONE, taper=-.3); v.cyl(16, 8.5, 4.2, 13, 14, INKY)
    a = ph * np.pi / 4; dx, dy = np.cos(a) * 2, np.sin(a) * 1.5
    v.box(16 - dx * 1.2, 8.5 - dy * 1.2, 13, 17 - dx * 1.2, 9.5 - dy * 1.2, 14, '#5a5a7a')               # a swirl in the ink
    v.rod((16 + dx, 8.5 + dy, 13), (16 + dx * 2.6 + 2, 8.5 + dy * 2.6 - 1, 21), 1.0, '#c4beb0'); pots(v)


@fixture('ink_vat@2', 2, 1, 26, 8)
def _(v, ph=0):
    """REFERENCE: a colorman's grinding slab: a thick slab of marble on a sturdy table, a pool of ink ground out on it, and the muller (a squat glass cone with a flat foot and a knob to hold) standing on the slab. Jars along the side. Working (0.88.0): the muller is ground round and round the pool."""
    table(v, 2, 2, 30, 15, 10, WOOD); v.box(4, 4, 10, 23, 13, 12, MARBLE); v.speck(5, ['#c8c4bc'], 4, 4, 11, 23, 13, 12, .15)
    v.box(7, 6, 12, 18, 11, 13, INKY); v.box(9, 5, 12, 16, 12, 13, INKY)
    a = ph * np.pi / 4; cx, cy = 13.5 + np.cos(a) * 3.6, 8.5 + np.sin(a) * 1.8
    v.box(cx - 3, cy - 2, 12, cx + 3, cy + 2, 13, '#4a4a66')                                           # the ink spread wet where the muller has been
    v.cyl(cx, cy, 2.8, 12, 14, '#bfe0ea'); v.cyl(cx, cy, 1.5, 14, 18, '#bfe0ea'); v.ell(cx, cy, 18.5, 2, 2, 1.6, '#d8f0f6')
    for y, c in ((5, '#2a4a8a'), (9, '#a83a6a'), (13, '#c8a020')): v.cyl(27, y, 1.6, 10, 14, c); v.cyl(27, y, 1, 14, 15, '#d8d0c0')


@fixture('ink_vat@3', 2, 1, 30, 8)
def _(v, ph=0):
    """REFERENCE: a hand quern: two round millstones on a stout timber stand, the lower bound with an iron band, the upper turned by an upright handle set near its rim, a dark eye at the center where the color is fed in. Working (0.88.0): the handle and the upper stone go round, the grooves in its face turning with it."""
    v.box(6, 2, 0, 26, 15, 8, DARKW, seam=('x', 5)); v.box(5, 1, 7, 27, 16, 9, WOOD)
    v.cyl(16, 8.5, 7, 9, 13, '#8e8a80'); v.cyl(16, 8.5, 7.3, 10, 11, IRON); v.cyl(16, 8.5, 6.3, 13, 17, '#aaa69a'); v.speck(4, ['#96928a'], 9, 2, 13, 23, 15, 17, .2)
    a = ph * np.pi / 4
    for b in (a + np.pi * .5, a + np.pi * 1.5, a + np.pi):
        for r in (2.5, 3.5, 4.5, 5.5): v.box(16 + np.cos(b) * r, 8.5 + np.sin(b) * r, 16, 16 + np.cos(b) * r + 1, 8.5 + np.sin(b) * r + 1, 17, '#7e7a70')   # grooves in the stone's face
    hx, hy = 16 + np.cos(a) * 4.5, 8.5 + np.sin(a) * 4.5
    v.cyl(16, 8.5, 1.6, 16, 17, INKY); v.cyl(hx, hy, .9, 17, 23, DARKW); v.ell(hx, hy, 23.5, 1.5, 1.5, 1.3, DARKW); pots(v, 12)
    v.box(15, 15, 9, 17, 17, 10, INKY); v.box(15, 16, 8 - ph % 2, 17, 17, 9, INKY)                     # ink running out of the spout


@fixture('ink_vat@4', 2, 1, 32, 8)
def _(v, ph=0):
    """REFERENCE: a two-roll ink mill: two cast-iron side frames, a pair of steel rolls side by side between them, a hopper over the nip, a tray beneath to catch the ink, a crank wheel on one end. Working (0.88.0): the crank goes round, the rolls turn toward each other carrying bands of ink over them."""
    for x in (4, 23): v.box(x, 3, 0, x + 3, 14, 19, CAST)
    v.box(7, 3, 2, 23, 14, 4, '#6a6a76'); v.box(8, 4, 4, 22, 13, 5, INKY)
    xcyl(v, 7, 23, 6, 13, 2.9, BRIGHT); xcyl(v, 7, 23, 11.5, 13, 2.9, BRIGHT)
    a = ph * np.pi / 4
    for k in range(3):
        roll_mark(v, 7, 23, 6, 13, 2.7, a + k * 2 * np.pi / 3, INKY); roll_mark(v, 7, 23, 11.5, 13, 2.7, np.pi - a - k * 2 * np.pi / 3, INKY)   # ink carried round on the rolls
    v.box(7, 7, 16, 23, 11, 18, CAST); v.box(10, 6, 18, 20, 12, 24, '#6a6a76'); v.box(10, 6, 22, 20, 12, 23, BRASS); v.box(11, 7, 24, 19, 11, 25, INKY)
    hy, hz = 8.5 + np.cos(a) * 4.2, 13 + np.sin(a) * 4.2
    xcyl(v, 26, 27, 8.5, 13, 1.2, BRIGHT); xcyl(v, 27, 29, 8.5, 13, 6, '#3a3844'); xcyl(v, 29, 30, 8.5, 13, 1.6, BRASS); v.rod((29, hy, hz), (31, hy, hz), .9, DARKW)


@fixture('ink_vat@5', 2, 1, 36, 8)
def _(v, ph=0):
    """REFERENCE: a triple roll mill: three polished rolls in a row in a heavy steel frame, a brass apron scraping the finished ink into a pan at the front, hand wheels on top to set the gap, and a flywheel on the end. Working (0.88.0): the flywheel turns and bands of ink run across the rolls."""
    v.box(2, 2, 0, 25, 15, 4, STEELD)
    for x in (2, 22): v.box(x, 2, 4, x + 3, 15, 21, '#7c8494'); v.cyl(x + 1.5, 8.5, .8, 21, 24, BRIGHT); v.cyl(x + 1.5, 8.5, 2.2, 24, 25, BRASS)
    for y in (4.5, 8.5, 12.5): xcyl(v, 5, 22, y, 16, 2.3, BRIGHT)
    a = ph * np.pi / 4
    for j, y in enumerate((4.5, 8.5, 12.5)):
        for k in range(2): roll_mark(v, 5, 22, y, 16, 2.1, (a if j % 2 else -a) + k * np.pi, INKY)
    v.box(5, 13, 9, 22, 15, 11, BRASS); v.box(5, 12, 4, 22, 16, 7, '#6a6a76'); v.box(6, 13, 7, 21, 15, 8, INKY)
    xcyl(v, 25, 27, 8.5, 15, 1.2, BRIGHT); xcyl(v, 27, 30, 8.5, 15, 8, '#3a3844'); xcyl(v, 27, 30, 8.5, 15, 6, STEELD); xcyl(v, 30, 31, 8.5, 15, 2, BRASS)
    xcyl(v, 27, 31, 8.5 + np.cos(a) * 6.2, 15 + np.sin(a) * 6.2, 1.3, BRASS)          # a brass weight on the rim shows it turning


@fixture('card_press', 3, 2, 30, 8)
def _(v, ph=0):
    """REFERENCE: a galley proof press: a flat iron bed on a wooden bench, the type and a sheet lying on it, and a heavy iron cylinder that is rolled over them by hand along two rails. Working (0.88.0): the cylinder rolls the length of the bed, printing the sheet as it goes, and back; its end turns as it rolls."""
    table(v, 4, 6, 44, 26, 12, PINE, skirt=True); cards_on_front(v, 9, 3, 5, 6)
    v.box(8, 9, 12, 40, 23, 14, '#4a4a56'); v.box(12, 11, 14, 26, 21, 15, PAPER)
    for y in (9, 22): v.box(8, y, 14, 40, y + 1, 15, IRON)
    cx = seq(ph, 35, 30, 25, 20, 15, 20, 25, 30)
    prints(v, 13, 12, 15, cols=3, rows=2, w=3, d=4, gap=1, frm=12 if ph >= 4 else cx + 2)
    ycyl(v, 9, 23, cx, 18.5, 3.5, '#3a3844'); turn_mark(v, 22.5, cx, 18.5, 3.2, -cx / 3.5, '#8a8896', .6)
    ycyl(v, 7, 9, cx, 18.5, 1.1, BRASS); ycyl(v, 23, 25, cx, 18.5, 1.1, BRASS)
    v.paint('b', 8, 9, ['s' * 32], {'s': shade(rgb(PINE), -1)})


@fixture('card_press@3', 3, 2, 46, 8)
def _(v, ph=0):
    """REFERENCE: a jobbing platen press of the Gordon kind, seen from its flywheel side: a compact cast-iron body on a wide foot, the bed upright and the platen standing open before it like a clam shell, a round ink disc above the bed, a feed board with its pile of sheets at waist height, a treadle at the foot, and the big spoked flywheel on the near side. Dark green enamel with brass. Working (0.88.0): the flywheel turns, the treadle goes down, the platen shuts on the bed and opens, the ink disc turns and the next sheet is lifted from the pile."""
    DG = '#254838'; d = seq(ph, 0, 1, 2, 3, 3, 2, 1, 0)
    v.box(8, 8, 0, 40, 24, 3, DG); v.box(14, 10, 3, 30, 22, 24, GREEN, seam=('x', 8)); v.box(22, 13, 24, 28, 19, 37, GREEN)
    v.box(28, 10, 20, 31, 22, 38, GREEN)                                                                       # the bed, upright
    v.box(30, 12, 15, 36, 20, 18, DG); v.box(34 - d, 10, 16, 37 - d, 22, 33, '#3a6a56'); v.paint('l', 2, 31, ['pppppppp'] * 10, {'p': PAPER}, lim=(33 - d, 36 - d))   # the platen, a sheet on it
    v.cyl(26, 16, 6.6, 38, 40, BRIGHT); v.cyl(26, 16, 5.2, 39, 40, '#1a161f')                                   # the ink disc
    b = ph * np.pi / 4; v.rod((26, 16, 39.5), (26 + np.cos(b) * 4.4, 16 + np.sin(b) * 4.4, 39.5), .6, '#5a5670')   # a streak of ink on it, going round
    v.box(40, 13, 0, 43, 19, 20, GREEN); v.box(38, 9, 20, 47, 23, 22, WOOD); v.box(40, 11, 22, 46, 21, 25, PAPER)
    if ph in (6, 7):
        px, pz = seq(ph - 6, (39, 26), (37, 28)); v.box(px, 11, pz, px + 6, 21, pz + 1, PAPER)       # the next sheet, lifted off the pile
    v.box(30, 24, 0, 40, 29, 2 - (d >= 2), IRON)
    ycyl(v, 22, 25, 20, 14, 1.4, BRIGHT); wheel(v, 25, 27, 20, 14, 11, DG, turn=ph * np.pi / 8, col='#3a7a5e')


@fixture('card_press@4', 3, 2, 46, 8)
def _(v, ph=0):
    """REFERENCE: a flatbed cylinder press of the Wharfedale kind: a long low iron frame, a flat bed under a great impression cylinder set across the middle between two cheeks, a feed board sloping up behind the cylinder with sheets on it, and a spoked flywheel on the near side. Blue-black enamel with brass. Working (0.88.0): the flywheel turns, and the bed carries the sheet in under the turning cylinder, printed as it comes out, and back."""
    d = seq(ph, 0, 3, 6, 9, 12, 9, 6, 3)
    v.box(3, 7, 0, 45, 25, 14, NAVY, seam=('x', 14)); v.box(5, 9, 14, 43, 23, 16, '#4a4a56'); v.box(7 + d, 11, 16, 19 + d, 21, 17, PAPER)
    prints(v, 8 + d, 12, 17, cols=3, rows=2, w=3, d=4, gap=1, frm=99 if ph == 0 else 27)
    for y in (6, 24): v.box(23, y, 14, 31, y + 2, 29, NAVY)
    ycyl(v, 8, 24, 27, 22, 6, BRIGHT); ycyl(v, 13, 15, 27, 22, 6.3, BRASS); turn_mark(v, 23.5, 27, 22, 5.4, -d / 6, '#6a7286', .7)
    for y in (9, 21): v.box(42, y, 16, 44, y + 2, 35, NAVY)
    for i in range(7):
        v.box(30 + i * 2, 9, 28 + i, 32 + i * 2, 23, 30 + i, WOOD)
        if i >= 2: v.box(30 + i * 2, 11, 30 + i, 32 + i * 2, 21, 31 + i, PAPER)
    v.paint('f', 34, 10, ['bbbbbbbb', 'bbbbbbbb'], {'b': BRASS})
    ycyl(v, 25, 27, 11, 11, 1.3, BRIGHT); wheel(v, 27, 29, 11, 11, 9, '#1c2438', turn=ph * np.pi / 8, col='#4a5a8a')


@fixture('card_press@5', 3, 2, 54, 8)
def _(v, ph=0):
    """REFERENCE: a web rotary press: a tall open steel frame holding three cylinders stacked and geared together; a reel of paper at one end feeds a web through them and out on to a delivery table; a big brass gear on the near side, oil cups on top. Working (0.88.0): the gear and the cylinders turn, the reel unwinds, the web runs through and printed sheets drop on the delivery pile."""
    v.box(2, 7, 0, 46, 25, 6, STEELD, seam=('x', 11))
    for x in (15, 31):
        for y in (8, 22): v.box(x, y, 6, x + 3, y + 3, 42, '#7c8494')
    for y in (8, 22): v.box(15, y, 39, 34, y + 3, 42, '#7c8494')
    for x in (16.5, 32.5): v.cyl(x, 16.5, 1.4, 42, 45, BRASS)
    v.box(15, 15, 40, 34, 18, 42, '#7c8494')
    for k, (cz, c) in enumerate(((13, '#6a6a76'), (23, '#c8a040'), (33, BRIGHT))):
        ycyl(v, 9, 25, 24.5, cz, 5, c); turn_mark(v, 24.5, 24.5, cz, 4.4, (1 if k % 2 else -1) * ph * np.pi / 4, '#3a3a46', .6)
    for y in (10, 20): v.box(6, y, 6, 8, y + 2, 13, STEELD)                                                # the reel on its stand
    ycyl(v, 9, 23, 7, 13, 1, BRIGHT); ycyl(v, 11, 21, 7, 13, 5, PAPER); turn_mark(v, 20.5, 7, 13, 4.4, -ph * np.pi / 4, '#c8c0a8', .6)
    v.box(7, 11, 17, 21, 21, 18, PAPER, seam=('x', 4, ph), dark=.92); v.box(28, 11, 27, 40, 21, 28, PAPER, seam=('x', 4, ph), dark=.92)   # the web in, and the printed web out
    v.box(36, 9, 6, 45, 23, 26, STEELD); v.box(37, 11, 26, 44, 21, 29 + (ph >= 4), PAPER)
    for i, c in enumerate(CARDS[:3]): v.paint('t', 38 + i * 2, 13, ['c', 'c', 'c', 'c', 'c', 'c'], {'c': c}, lim=(28, 31))
    if ph in (2, 3):
        sx, sz = seq(ph - 2, (39, 31), (38, 30)); v.box(sx, 11, sz, sx + 6, 21, sz + 1, PAPER); v.paint('t', sx + 1, 13, ['c.c.c'] * 6, {'c': CARDS[3]}, lim=(sz, sz + 1))   # a sheet dropping on the pile
    ycyl(v, 25, 27, 24.5, 23, 7, BRASS); ycyl(v, 25, 27, 24.5, 23, 4.5, '#b88a20'); wheel(v, 25, 27, 24.5, 23, 7, BRASS, hub=BRIGHT, turn=ph * np.pi / 8, col='#7a5a10')


@fixture('card_cutter', 2, 1, 22, 8)
def _(v, ph=0):
    """REFERENCE: the plainest way to cut a card: a table, a wooden board, a steel rule laid across the printed sheet and a knife to draw along it. Working (0.88.0): the knife is drawn the length of the rule, scoring the sheet; then the cut strip is lifted off and laid on the pile."""
    table(v, 1, 1, 31, 15, 12, PINE); v.box(4, 3, 12, 22, 13, 13, '#b08a58')
    v.box(7, 5, 13, 16 if ph >= 4 else 20, 11, 14, PAPER)                                     # the sheet: once the strip is cut, only the left of it
    prints(v, 8, 6, 14, cols=2, w=2, d=4, frm=0)
    if ph < 4: prints(v, 16, 6, 14, cols=1, w=3, d=4)
    v.box(13, 3, 14, 15, 13, 15, '#c8ccd4')                                                  # the rule
    if ph < 4:
        k = seq(ph, 1, 3, 5, 7)
        v.box(15, 5, 13, 16, min(11, k + 4), 14, '#6a6458')                                     # the scored line behind the knife
        v.box(15, k, 14, 16, k + 4, 15, '#e8ecf4'); v.box(15, max(0, k - 3), 15, 16, k, 16, DARKW)    # the knife: blade on the sheet, handle raised behind
    else:
        v.box(15, 2, 16, 16, 6, 17, '#e8ecf4'); v.box(15, 0, 17, 16, 2, 18, DARKW)              # lifted back to the head of the rule
        sx, sz = seq(ph - 4, (16, 14), (19, 17), (22, 18), (24, 16))                          # the strip carried over to the pile
        v.box(sx, 5, sz, sx + 4, 11, sz + 1, PAPER); v.box(sx + 1, 6, sz, sx + 3, 10, sz + 1, CARDS[2])
    v.box(24, 4, 12, 29, 11, 15, PAPER); v.box(24, 4, 15, 29, 11, 16, '#3b5c8a')


@fixture('card_cutter@3', 2, 1, 36, 8)
def _(v, ph=0):
    """REFERENCE: a lever guillotine: two iron side frames joined by a head beam, a wide blade that comes straight down between them on to the pile, and a long hand lever with a red grip rising from the right-hand frame. Working (0.88.0): the lever is hauled down, the blade drops through the pile, and the cut cards are slid out the front."""
    d = seq(ph, 0, 1, 2, 3, 3, 2, 1, 0)
    v.box(2, 2, 0, 30, 15, 10, CAST, seam=('x', 7)); v.box(1, 1, 10, 31, 16, 12, '#6a6a76')
    for x in (4, 24): v.box(x, 6, 12, x + 2, 10, 28, IRON)
    v.box(4, 6, 26, 26, 10, 29, IRON); v.box(6, 7, 18 - d, 24, 9, 23 - d, '#c8ccd4'); v.box(6, 7, 18 - d, 24, 9, 19 - d, '#f0f2f6')
    s = seq(ph, 0, 0, 0, 0, 1, 3, 9, 9)                                           # the cut part of the pile slides forward, then is taken away
    v.box(9, 4, 12, 21, 9, 15, PAPER)
    if s < 9: v.box(9, 9 + s, 12, 21, 14 + s, 15, PAPER)
    if 3 <= ph <= 5: v.box(9, 9 + s, 14, 21, 10 + s, 15, '#b8b2a4')              # the fresh cut face
    v.rod((25, 8, 27), (31 - d * .4, 8, 34 - d * 4), .9, IRON); v.ell(31 - d * .4, 8, 34.5 - d * 4, 1.7, 1.7, 1.7, RED)


@fixture('card_cutter@4', 2, 1, 40, 8)
def _(v, ph=0):
    """REFERENCE: a heavy iron guillotine: a closed cast arch over the table, a clamp bar screwed down on the pile by a brass hand wheel on top, a broad blade behind it, a brass maker's plate on the head. Black iron. Working (0.88.0): the wheel turns, the clamp comes down on the pile, the blade drops through it, and the cut strip slides out the front."""
    BL = '#33313c'; d = seq(ph, 0, 1, 3, 5, 6, 4, 2, 0); c = 2 if 1 <= ph <= 6 else 0
    v.box(1, 1, 0, 31, 15, 11, BL, seam=('x', 10)); v.box(0, 0, 11, 32, 16, 13, '#5a5866')
    for x in (3, 25): v.box(x, 5, 13, x + 4, 11, 32, BL)
    v.box(3, 5, 29, 29, 11, 33, BL); v.paint('f', 11, 31, ['bbbbbbbbbb'], {'b': BRASS})
    v.box(7, 7, 21 - d, 25, 9, 27 - d, '#c8ccd4'); v.box(7, 7, 21 - d, 25, 9, 22 - d, '#f0f2f6')
    v.box(8, 9, 17 - c, 24, 11, 19 - c, '#5a5866'); v.cyl(16, 8, 1, 33, 36, BRIGHT); v.cyl(16, 8, 4.5, 36, 37, BRASS)
    a = ph * np.pi / 4; v.box(16 + np.cos(a) * 3.2 - .6, 8 + np.sin(a) * 3.2 - .6, 37, 16 + np.cos(a) * 3.2 + .6, 8 + np.sin(a) * 3.2 + .6, 39, '#7a5a10')       # the wheel's grip, going round
    s = seq(ph, 0, 0, 0, 0, 0, 1, 3, 9)
    v.box(10, 3, 13, 22, 11, 15, PAPER)
    if s < 9: v.box(10, 11 + s, 13, 22, 14 + s, 15, PAPER)
    if 4 <= ph <= 6: v.box(10, 11 + s, 14, 22, 12 + s, 15, '#b8b2a4')


@fixture('card_cutter@5', 2, 1, 42, 8)
def _(v, ph=0):
    """REFERENCE: a die-cutting press: a steel bed carrying the printed sheet, a head that slides on four bright columns and drives the die (a block set with steel rules in the shape of cards) straight down, a brass hand wheel above, and a tray at the side where the cut cards pile up. Working (0.88.0): the die comes down hard on the sheet and lifts, a cut card is thrown to the tray, and the next sheet is fed in."""
    d = seq(ph, 0, 3, 6, 7, 4, 1, 0, 0); f = seq(ph, 0, 0, 0, 0, 0, 0, -7, -3)
    v.box(1, 1, 0, 31, 15, 10, STEELD, seam=('x', 10)); v.box(2, 2, 10, 24, 14, 12, '#9aa2b0'); v.box(max(2, 5 + f), 4, 12, 21 + f, 12, 13, PAPER)
    for i, c in enumerate(CARDS[:3]):
        x = 6 + i * 5 + f
        if x >= 2: v.paint('t', x, 5, ['cccc'] * 6, {'c': c}, lim=(12, 13))
        if x >= 2 and 3 <= ph <= 5: v.paint('t', x - 1, 4, ['kkkkkk', 'k....k', 'k....k', 'k....k', 'k....k', 'k....k', 'k....k', 'kkkkkk'], {'k': '#5a5866'}, lim=(12, 13))   # the die's cuts
    for (x, y) in ((4, 4), (22, 4), (4, 12), (22, 12)): v.cyl(x, y, 1, 12, 30, BRIGHT)
    v.box(2, 2, 28, 24, 14, 33, STEELD); v.box(5, 4, 20 - d, 21, 12, 24 - d, '#5a5866'); v.cyl(13, 8, 2, 24 - d, 28, BRIGHT)
    v.cyl(13, 8, 1, 33, 37, BRIGHT); v.cyl(13, 8, 5, 37, 38, BRASS); v.paint('f', 9, 31, ['bbbbbbbb'], {'b': BRASS})
    a = ph * np.pi / 4; v.box(13 + np.cos(a) * 3.6 - .6, 8 + np.sin(a) * 3.6 - .6, 38, 13 + np.cos(a) * 3.6 + .6, 8 + np.sin(a) * 3.6 + .6, 40, '#7a5a10')
    up = 1 if 5 <= ph <= 7 else 0
    v.box(25, 3, 10, 31, 13, 12, WOOD); v.box(26, 4, 12, 30, 11, 16 + up, PAPER); v.box(26, 4, 16 + up, 30, 11, 17 + up, '#3b5c8a')
    if ph in (4, 5):
        cx, cz = seq(ph - 4, (21, 15), (24, 19))                                              # a cut card thrown to the tray
        v.box(cx, 5, cz, cx + 4, 11, cz + 1, PAPER); v.box(cx + 1, 6, cz, cx + 3, 10, cz + 1, CARDS[1])


@fixture('townhouse', 3, 2, 42)
def _(v):
    v.box(3, 4, 0, 16, 13, 30, STEEL); v.box(3, 4, 0, 16, 13, 2, shade(rgb(STEEL), -2))
    v.paint('f', 5, 27, ['v.v', '...', 'v.v', '...', 'v.v'], {'v': shade(rgb(STEEL), -2)}); v.paint('f', 11, 15, ['b', 'b'], {'b': BRASS})
    for x in (22, 41): v.box(x, 5, 0, x + 2, 8, 14, DARKW); v.box(x - 1, 3, 0, x + 3, 10, 2, DARKW)
    v.box(21, 5, 14, 44, 8, 28, '#b89058'); note = {'k': DARKW, 'p': PAPER, 'r': RED, 'y': '#ffe06a', 'b': '#5a8ae8'}
    for face in 'f':
        v.paint(face, 21, 27, ['k' * 23] + ['k' + '.' * 21 + 'k'] * 12 + ['k' * 23], note)
        v.paint(face, 24, 25, ['prp', 'ppp', 'ppp', 'ppp'], note); v.paint(face, 30, 24, ['yyyy', 'yyyy', 'yyyy'], note); v.paint(face, 37, 25, ['pbp', 'ppp', 'ppp'], note); v.paint(face, 28, 19, ['ppppp', 'ppppp'], note); v.paint(face, 36, 19, ['yyy', 'yyy', 'yyy'], note)
    v.paint('b', 4, 27, ['k' * 23] + ['k' + '.' * 21 + 'k'] * 12 + ['k' * 23], {'k': DARKW})
    table(v, 20, 15, 40, 27, 10, WOOD)
    v.cyl(26, 20, 1.6, 10, 13, PAPER); v.ell(34, 21, 12.5, 3, 2.6, 2.6, '#c87a4a'); v.cyl(34, 21, 1, 14.5, 16, '#c87a4a'); v.rod((36.5, 21, 12.5), (38.5, 21, 14), .7, '#c87a4a')
    stool(v, 15.5, 23); stool(v, 44, 23)


@fixture('workshop', 3, 1, 40, 4)
def _(v, ph=0):
    d = UD[ph]
    table(v, 2, 3, 46, 14, 12, PALE)
    v.box(3, 3, 12, 45, 5, 27, DARKW); t = {'i': '#b4b4c0', 'w': WOOD, 'k': '#2a2a32', 'b': BRASS}
    v.paint('f', 7, 25, ['iiiiiii.', 'iiiiiiww', 'i.i.i.ww', '......ww'], t)                 # a saw
    v.paint('f', 19, 25, ['iiiii', 'iiiii', '..w..', '..w..', '..w..', '..w..', '..w..'], t)       # a hammer
    v.paint('f', 28, 25, ['i.i', 'iii', '.i.', '.i.', '.i.', '.i.', '.i.'], t)                   # a wrench
    v.paint('f', 35, 25, ['bbbbbb', 'b....b', 'b....b', 'b....b', 'bbbbbb'], t); v.paint('f', 36, 17, ['k', 'k', 'k'], t)
    v.paint('b', 4, 25, ['s' * 40] + ['.' * 40] * 5 + ['s' * 40] + ['.' * 40] * 5 + ['s' * 40], {'s': shade(rgb(DARKW), -1)})
    v.box(35, 8, 12, 42, 13, 15, IRON); v.box(37, 8, 15, 40, 13, 17, IRON); v.rod((38.5, 13.5, 14), (38.5, 13.5, 10), .6, '#b4b4c0')
    card_flat(v, 8, 7, 12, CARDS[1]); v.box(16, 7, 12, 26, 12, 13, PAPER)
    v.rod((33, 10, 13), (28.5, 9.5, 13.8 + d * 2), .7, WOOD); v.box(27, 8, 13 + d * 2, 30, 11, 15 + d * 2, IRON)      # a mallet, tapping


@fixture('fence', 1, 1, 22)
def _(v):
    v.cyl(8, 8, 3, 0, 2, BRASS); v.cyl(8, 8, 1.3, 2, 14, BRASS); v.ell(8, 8, 15, 2.1, 2.1, 2.1, BRASS)
    v.rod((8, 8, 12), (0, 8, 9.5), .8, RED); v.rod((8, 8, 12), (16, 8, 9.5), .8, RED)


@fixture('stone_marker', 1, 1, 34)
def _(v):
    v.box(3, 5, 0, 13, 11, 2, SLATE); v.box(3, 7, 2, 13, 8, 28, CARDBACK); v.box(3, 8, 2, 13, 9, 28, PAPER)
    v.paint('f', 4, 26, ['bbbbbbbb'] * 3 + ['bbyyyybb', 'byyyyyyb', 'bykyykyb', 'byyyyyyb', 'byykkyyb', 'bbyyyybb'] + ['bbbbbbbb'] * 3 + ['........', 'kkkkkk..', '........', 'kkkk....', '........', 'kkkkk...'],
            {'b': '#5a8ae8', 'y': '#ffd04a', 'k': '#3a3a46'})
    v.paint('b', 4, 26, ['gggggggg'] + ['g......g'] * 20 + ['gggggggg'], {'g': BRASS})


def tree(v, leaf, bloom=None, seed=1):
    pot(v, 8, 8); v.cyl(8, 8, 1.2, 7, 19, '#6a4a30')
    for cx, cy, cz, r in ((8, 8, 24, 6.6), (5, 7, 21, 4.2), (11, 9, 21.5, 4.2), (8, 8, 28.5, 4.6)): v.ell(cx, cy, cz, r, min(r, 6.2), r * .92, leaf)
    v.speck(seed, [shade(rgb(leaf), -1), shade(rgb(leaf), 1)] + ([bloom] if bloom else []), 0, 0, 15, 16, 16, 36, .5)


@fixture('oak', 1, 1, 40)
def _(v): tree(v, '#3a8a4a', None, 1)


@fixture('blossom', 1, 1, 40)
def _(v): tree(v, '#e88ab0', '#ffd0e0', 2)


@fixture('bench', 2, 1, 24)
def _(v):
    for x in (3, 27): v.box(x, 5, 0, x + 2, 12, 6, DARKW); v.box(x, 4, 6, x + 2, 6, 16, DARKW)
    v.box(2, 5, 6, 30, 12, 8, WOOD, seam=('y', 3)); v.box(2, 4, 13, 30, 5, 16, WOOD); v.box(2, 4, 9, 30, 5, 11, WOOD)


@fixture('flowerbed', 2, 1, 24)
def _(v):
    v.box(2, 4, 0, 30, 12, 8, PALE, seam=('x', 7)); v.box(1, 3, 6, 31, 13, 8, shade(rgb(PALE), -1)); v.box(3, 5, 7, 29, 11, 8, '#4a3426')
    for i, c in enumerate(('#e84a5a', '#ffd04a', '#ffffff', '#e88ab0', '#9a5ae0')):
        cx = 6 + i * 5; v.ell(cx, 8, 9.5, 2.7, 2.7, 2.4, ('#3a8a4a', '#4aa85a')[i % 2]); v.box(cx - 1, 7, 11, cx + 1, 9, 12, c); v.box(cx, 8, 12, cx + 1, 9, 13, c)


@fixture('hero_statue', 2, 2, 56)
def _(v):
    st, lt = '#9a9aa2', '#b4b4bc'
    v.box(5, 8, 0, 27, 26, 3, '#82828c'); v.box(7, 10, 3, 25, 24, 12, st); v.paint('f', 11, 9, ['bbbbbbbbbb', 'bkkkkkkkkb', 'bbbbbbbbbb'], {'b': BRASS, 'k': '#7a5a10'})
    v.box(12, 15, 12, 15, 19, 22, lt); v.box(17, 15, 12, 20, 19, 22, lt)           # legs
    v.box(11, 14, 22, 21, 20, 32, lt); v.ell(16, 17, 35.4, 3.3, 3.3, 3.8, lt)       # body and head
    v.box(9, 15, 23, 11, 19, 31, lt)                                                # one arm at the side
    v.box(21, 15, 28, 23, 19, 40, lt); v.box(19, 16, 40, 26, 18, 48, lt); v.paint('f', 20, 46, ['ssss', 'ssss', 'ssss', 'ssss'], {'s': st}); v.paint('b', 7, 46, ['ssss', 'ssss', 'ssss', 'ssss'], {'s': st})      # the other holds a card up
    v.box(11, 14, 22, 21, 15, 30, st)                                               # a short cape down the back


@fixture('crates', 1, 1, 26)
def _(v):
    v.box(2, 3, 0, 13, 13, 9, '#b89058'); v.box(4, 4, 9, 14, 12, 17, '#c8a468')
    fr = lambda w, h: ['k' * w] + ['k' + '.' * (w - 2) + 'k'] * (h - 2) + ['k' * w]
    for face, u0, u1, w0, w1 in (('f', 2, 4, 11, 10), ('b', 3, 2, 11, 10), ('l', 3, 4, 10, 8), ('r', 3, 4, 10, 8)):
        v.paint(face, u0, 8, fr(w0, 9), {'k': '#8a6438'}); v.paint(face, u1, 16, fr(w1, 8), {'k': '#9a7444'})
    v.paint('t', 4, 4, fr(10, 8), {'k': '#9a7444'})


@fixture('training_yard', 1, 1, 34)
def _(v):
    straw = '#d8b86a'
    v.box(3, 7, 0, 13, 9, 2, DARKW); v.box(7, 3, 0, 9, 13, 2, DARKW); v.cyl(8, 8, 1.2, 2, 14, DARKW)
    v.cyl(8, 8, 3.8, 12, 23, straw, ry=2.9); v.box(1, 7, 19, 15, 9, 21, DARKW); v.ell(8, 8, 25.6, 2.9, 2.7, 3, straw)
    v.paint('f', 6, 19, ['.rr.', 'rwwr', 'rwwr', '.rr.'], {'r': RED, 'w': PAPER}); v.paint('f', 5, 13, ['kkkkkk'], {'k': '#8a6438'}); v.paint('b', 5, 13, ['kkkkkk'], {'k': '#8a6438'})


# ------------------------------------------------------------------ goods beyond single cards: what makes them, and what sells them
PACKS = ('#e85a6a', '#5a8ae8', '#6ac86a', '#e8b230', '#9a5ae0')


def booster(v, x, y, z, c, face='f'):
    """A sealed booster pack standing on its end: foil, crimped top, a band of color."""
    v.box(x, y, z, x + 4, y + 2, z + 6, c); v.box(x, y, z + 5, x + 4, y + 2, z + 6, '#e8e8f0'); v.box(x, y, z, x + 4, y + 2, z + 1, '#e8e8f0')
    for f in 'fb': pass


@fixture('sleeve_cutter', 3, 1, 36, 8)
def _(v, ph=0):
    """A sleeve cutter: a ruled board with a trimming arm along its edge, cut sleeves stacked, and boxes of them. Working (0.88.0): the arm comes right down through the sheet and up again, and the cut sleeve is laid on the stack."""
    d = seq(ph, 0, 3, 6, 9, 9, 6, 3, 0)                                            # the blade arm comes down
    table(v, 2, 3, 46, 13, 11, PALE)
    v.box(5, 4, 11, 23, 12, 12, '#4a6a52'); v.paint('t', 6, 5, ['w.........w.....w', '.................', '.................', '.................', '.................', 'w.........w.....w'], {'w': '#cfe8d4'})      # the cutting board, ruled
    v.box(5, 11, 12, 23, 12, 13, IRON); v.rod((5.5, 11.5, 13), (20 + d * .2, 11.5, 22 - d), .9, IRON); v.ell(21 + d * .2, 11.5, 22.6 - d, 1.8, 1.6, 1.8, RED)      # the blade arm
    cut = 4 <= ph <= 6
    v.box(8, 5, 12, 13 if cut else 17, 10, 13, '#d8f0ff')                                       # a sheet under the blade, a sleeve shorter once cut
    if cut:
        cx, cz = seq(ph - 4, (14, 14), (20, 17), (27, 17))
        v.box(cx, 5, cz, cx + 5, 10, cz + 1, '#d8f0ff')
    v.box(27, 5, 11, 34, 11, 16, '#bfe4f8', seam=('z', 2)); v.paint('t', 28, 6, ['wwwww'], {'w': '#ffffff'})      # cut sleeves, stacked
    for z, c in ((11, CARDS[1]), (13, CARDS[4]), (15, CARDS[0])): v.box(37, 5, z, 44, 10, z + 2, c); v.box(37, 5, z + 1, 44, 10, z + 2, '#f6f0e0') if z == 15 else None      # boxed, ready for the rack
    v.paint('t', 38, 6, ['ccccc', 'ccccc'], {'c': CARDS[0]})


@fixture('binder_bench', 3, 1, 36, 8)
def _(v, ph=0):
    """A binder bench: an open binder, a glue pot and brush, finished binders in a row. Working (0.88.0): the brush is dipped in the pot, carried over and drawn down the binder's spine, and taken back."""
    table(v, 2, 3, 46, 13, 11, WOOD)
    v.box(5, 5, 11, 12, 11, 12, '#7a4a2e'); v.box(13, 5, 11, 20, 11, 12, '#7a4a2e'); v.box(12, 5, 11, 13, 11, 13, IRON)        # an open binder, rings up the middle
    v.box(6, 6, 12, 12, 10, 13, PAPER); v.box(13, 6, 12, 19, 10, 13, PAPER)
    v.paint('t', 7, 7, ['c.c', '...', 'c.c'], {'c': CARDS[1]}); v.paint('t', 15, 7, ['c.c', '...', 'c.c'], {'c': CARDS[3]})
    v.cyl(25, 8, 2.2, 11, 15, '#b8603a'); v.cyl(25, 8, 1.4, 14, 15, '#f0e8c8')                    # the glue pot
    bx, by, bz = seq(ph, (25, 8, 13), (25, 8, 18), (19, 7, 18), (13, 5, 14), (13, 7, 14), (13, 9, 14), (19, 8, 18), (25, 8, 19))
    if ph >= 4: v.box(12, 5, 13, 14, min(11, by + 1), 14, '#f0e8c8')                                # glue laid down the spine behind the brush
    v.box(bx - 1, by - .5, bz, bx + 1, by + 1.5, bz + 1, '#f0e8c8'); v.rod((bx, by, bz + 1), (bx + 2, by - 1.5, bz + 6), .6, DARKW)   # the brush
    for i, c in enumerate(('#7a4a2e', '#2f5a8a', '#8a2a3a', '#3f6a48')):                # finished binders, standing in a row
        v.box(31 + i * 3.5, 5, 11, 34 + i * 3.5, 11, 21, c)
        for f in 'fb': v.paint(f, (31 + int(i * 3.5) + 1) if f == 'f' else (48 - 34 - int(i * 3.5) + 1), 17, ['g'], {'g': BRASS})


@fixture('goods_rack', 3, 1, 46)
def _(v):
    v.box(3, 7, 0, 45, 9, 34, DARKW); v.box(2, 3, 0, 46, 13, 2, DARKW); v.box(2, 6, 34, 46, 10, 36, BRASS)      # a spine with a foot and a gilt cap: goods hang on both faces
    for side, y0, y1, f in ((0, 3, 7, 'b'), (1, 9, 13, 'f')):
        for z in (10, 21): v.box(4, y0, z, 44, y1, z + 1, DARKW)                          # two shelves a side
        for i in range(5):                                                                 # top: booster packs on pegs
            c = PACKS[(i + side) % 5]; x = 6 + i * 8
            v.box(x, y0 + 1 if side == 0 else y1 - 3, 25, x + 5, y0 + 3 if side == 0 else y1 - 1, 32, c)
            v.paint(f, (x if f == 'f' else 48 - x - 5), 31, ['wwwww', '.....', '.sss.', '.sss.', '.....', '.....', 'wwwww'], {'w': '#f0f0f6', 's': '#fff6c0'})
        for i in range(6):                                                                 # middle: boxed sleeves
            x = 5 + i * 6.5; v.box(x, y0 + 1 if side == 0 else y1 - 3, 11, x + 5, y0 + 3 if side == 0 else y1 - 1, 17, ('#bfe4f8', '#d8f0ff')[i % 2])
            v.paint(f, (int(x) if f == 'f' else 48 - int(x) - 5), 15, ['.ccc.', '.ccc.'], {'c': CARDS[(i + side) % 5]})
        for i, c in enumerate(('#7a4a2e', '#2f5a8a', '#8a2a3a', '#3f6a48', '#7a4a2e')):  # bottom: binders standing, and rolled mats
            x = 5 + i * 4; v.box(x, y0 + 1 if side == 0 else y1 - 3, 2, x + 3, y0 + 3 if side == 0 else y1 - 1, 9, c)
        for i, c in enumerate(('#3a6a9a', '#8a3a4a', '#3f8a5a')):
            x = 28 + i * 5.5; v.cyl(x + 2, (y0 + 2 if side == 0 else y1 - 2), 1.9, 2, 9, c); v.cyl(x + 2, (y0 + 2 if side == 0 else y1 - 2), .9, 8, 9, '#f6f0e0')


# ------------------------------------------------------------------ services: buying in, restoring, mail order, auctions
@fixture('appraisal_desk', 3, 1, 40)
def _(v):
    table(v, 2, 3, 46, 13, 12, DARKW, skirt=True)
    v.paint('f', 16, 9, ['gggggggggggggggg', 'g..............g', 'g..kk.kkk.kkk..g', 'g..............g', 'gggggggggggggggg'], {'g': BRASS, 'k': '#3a2a22'})      # a brass plate on the customer's side
    for x0 in (5, 27): v.box(x0, 3, 2, x0 + 16, 4, 9, shade(rgb(DARKW), -2)); v.paint('b', 48 - x0 - 16 + 7, 6, ['bb'], {'b': BRASS})      # drawers on the staff side
    v.box(6, 5, 12, 20, 11, 13, '#2f5a4a')                                              # a green baize pad
    card_flat(v, 8, 6, 13, CARDS[4]); card_flat(v, 14, 6, 13, CARDS[1])
    v.cyl(26, 8, 2.4, 12, 13, BRASS); v.cyl(26, 8, .8, 13, 19, BRASS); v.box(21, 7, 19, 31, 9, 20, BRASS)      # a balance: post, beam, two pans
    for x in (22, 30): v.cyl(x, 8, .5, 15, 19, BRASS); v.cyl(x, 8, 2.2, 14, 15, BRASS)
    v.box(36, 5, 12, 44, 11, 14, '#7a4a2e'); v.box(36, 5, 14, 44, 11, 15, PAPER); v.paint('t', 37, 6, ['kkkkk.', '......', 'kkkk..', '......', 'kkkkk.'], {'k': '#b8b0a0'})      # the ledger, open


@fixture('restoration_table', 3, 1, 40, 8)
def _(v, ph=0):
    """A restoration table: a clean mat, the card under a lens on an arm, pots of colour, a fine brush. Working (0.88.0): the brush is dipped, carried under the lens, worked to and fro over the card, and taken back to the pots."""
    table(v, 2, 3, 46, 13, 12, PALE)
    v.box(5, 4, 12, 23, 12, 13, '#e8e4d8')                                              # a clean white mat
    v.box(9, 6, 13, 15, 11, 14, PAPER); v.paint('t', 10, 7, ['cccc', 'c..c', 'cccc'], {'c': CARDS[2]})      # the card being worked on, under a lens on an arm
    v.cyl(20, 5.5, 1.6, 13, 14, IRON); v.rod((20, 5.5, 14), (18, 6.5, 22), .7, IRON); v.rod((18, 6.5, 22), (13, 8, 20), .7, IRON)
    v.ell(12, 8.3, 19.6, 3.4, 3.2, 1.0, IRON); v.ell(12, 8.3, 19.9, 2.5, 2.3, .9, GLASS)
    pc = ('#e84a5a', '#5a8ae8', '#ffd04a', '#f6f0e0')
    for i, c in enumerate(pc): v.cyl(27 + i * 3.6, 6, 1.4, 12, 15, c); v.cyl(27 + i * 3.6, 6, .8, 15, 16, '#3a3a46')      # pots of colour
    bx, by, bz = seq(ph, (27, 6, 16), (27, 7, 20), (21, 10, 18), (14, 11, 14.5), (10, 11, 14.5), (14, 10, 14.5), (10, 10, 14.5), (21, 10, 18))
    v.rod((bx, by, bz), (bx + 7, by + 2.5, bz + 3), .6, DARKW); v.box(bx - 1, by - .5, bz - .5, bx + 1, by + .5, bz + .5, pc[1])   # the brush, its tip wet with colour
    v.box(40, 5, 12, 45, 11, 16, '#bcdcf0', seam=('z', 2))                               # restored cards, sleeved and stacked
    v.box(5, 4, 4, 43, 12, 5, shade(rgb(PALE), -1)); v.box(8, 5, 5, 18, 11, 8, '#b89058'); v.box(24, 5, 5, 34, 11, 7, '#d8d0c0')      # a shelf underneath: a box of worn cards, blotting paper


@fixture('mail_desk', 3, 1, 44, 8)
def _(v, ph=0):
    """A mail-order desk: pigeonholes along the back, a parcel being made up, letters, a stamp and its pad. Working (0.88.0): the stamp is inked on the pad, carried over and brought down on the parcel, leaving its mark; the quill writes."""
    table(v, 2, 4, 46, 13, 11, WOOD, skirt=True)
    v.box(3, 3, 11, 45, 6, 30, DARKW)                                                   # pigeonholes along the back of the desk
    for r in range(3):
        for c in range(6):
            x0 = 5 + c * 6.6; z0 = 13 + r * 5.5
            v.box(x0, 5, z0, x0 + 5, 6, z0 + 4, shade(rgb(DARKW), -2))
            if (r * 3 + c * 5) % 4 != 0: v.box(x0 + 1, 5, z0, x0 + 4, 6, z0 + 1 + (r + c) % 3, ('#f6f0e0', '#e8d8a8', '#d8e8f0')[(r + c) % 3])
    v.paint('b', 4, 28, ['s' * 40] + ['.' * 40] * 8 + ['s' * 40] + ['.' * 40] * 7 + ['s' * 40], {'s': shade(rgb(DARKW), -1)})
    v.box(7, 7, 11, 19, 12, 16, '#b89058'); v.paint('t', 8, 9, ['tttttttttt'], {'t': '#e8d8a8'}); v.paint('f', 10, 14, ['rrrr', 'rrrr'], {'r': RED})      # a parcel, taped and stamped
    if ph >= 4: v.paint('t', 12, 8, ['rrr', 'r.r', 'rrr'], {'r': '#8a2a2a'})                     # the stamp's mark on it
    v.box(22, 8, 11, 30, 12, 12, PAPER); v.box(23, 8, 12, 29, 12, 13, '#e8d8a8')
    q = seq(ph, 0, 1, 2, 1, 0, 1, 2, 1)
    v.rod((24 + q, 10, 13), (26 + q, 9, 19), .5, '#f6f0e0')                                 # a quill, writing
    v.cyl(36, 9, 2.6, 11, 12, '#2a2a32')                                                    # the ink pad
    sx, sz = seq(ph, (36, 12), (36, 17), (28, 20), (14, 20), (14, 16), (14, 20), (28, 20), (36, 16))
    v.cyl(sx, 9, 2, sz, sz + 1.5, '#c03a3a'); v.cyl(sx, 9, .9, sz + 1.5, sz + 5, WOOD); v.ell(sx, 9, sz + 5.5, 1.7, 1.7, 1.5, PALE)   # the stamp
    v.cyl(42, 9, 1.6, 11, 12, '#2a2a32')
    v.paint('f', 5, 7, ['k' * 38], {'k': shade(rgb(WOOD), -1)})


@fixture('auction_block', 2, 2, 44)
def _(v):
    v.box(3, 6, 0, 29, 28, 4, DARKW, seam=('x', 6)); v.box(2, 5, 4, 30, 29, 6, '#8a2a3a')      # a low stage with a red cloth
    v.box(4, 7, 5, 28, 27, 6, '#a83a4a')
    v.box(12, 9, 6, 20, 15, 20, DARKW); v.box(11, 8, 20, 21, 16, 22, DARKW)                # the auctioneer's stand
    for i in range(6): v.box(11, 9 + i, 22 + (5 - i) // 2, 21, 10 + i, 23 + (5 - i) // 2, DARKW)
    v.paint('f', 14, 17, ['gggg', 'g..g', 'g..g', 'gggg'], {'g': BRASS})
    v.cyl(18.5, 12, 1.6, 24, 26, '#6a4a30'); v.rod((18.5, 12, 25), (21.5, 12, 30), .7, '#8a6a44')      # the gavel, resting on the slope
    v.box(5, 19, 6, 9, 23, 13, DARKW); v.box(4, 18, 13, 10, 24, 14, DARKW)                # an easel-stand to one side with the lot on it
    card_up(v, 4.5, 20, 14, CARDS[0], 5, 8)
    v.cyl(24, 22, 1, 6, 14, BRASS); v.cyl(24, 22, 2.2, 6, 7, BRASS); v.box(21, 21, 14, 27, 23, 19, PAPER); v.paint('f', 22, 18, ['rrrr', '....', 'kkkk'], {'r': RED, 'k': '#3a3a46'}); v.paint('b', 6, 18, ['rrrr', '....', 'kkkk'], {'r': RED, 'k': '#3a3a46'})      # the lot number on a post


# ------------------------------------------------------------------ premises: the window, the cellar, the sign over the door
@fixture('window_display', 3, 1, 40)
def _(v):
    v.box(2, 3, 0, 46, 13, 5, DARKW, seam=('x', 8)); v.box(1, 2, 5, 47, 14, 7, '#2f3f6a'); v.box(3, 4, 6, 45, 12, 7, '#3f5596')      # a plinth with a blue cloth
    for i, c in enumerate((CARDS[0], CARDS[2], CARDS[4])):                                # three cards on little easels, lit from above
        x = 7 + i * 14
        v.box(x, 6, 7, x + 7, 7, 8, BRASS); v.box(x + 3, 5, 7, x + 4, 7, 16, BRASS)
        for f, y in (('f', 7), ('b', 5)):
            pass
        v.box(x, 6, 8, x + 7, 7, 18, CARDBACK); v.box(x, 7, 8, x + 7, 8, 18, PAPER); v.box(x + 1, 7, 11, x + 6, 8, 17, c)
        v.paint('b', 48 - x - 7 + 1, 16, ['ggggg'] + ['g...g'] * 6 + ['ggggg'], {'g': BRASS})
    for x in (3, 44): v.box(x, 3, 7, x + 1, 4, 30, BRASS)                                 # two slim posts and a rail of little lamps
    v.box(3, 3, 29, 45, 4, 31, BRASS)
    for i in range(3): v.box(9 + i * 14, 3, 26, 12 + i * 14, 5, 29, '#fff0b0', glow=True)


@fixture('cellar_hatch', 2, 2, 20)
def _(v):
    v.box(2, 4, 0, 30, 28, 2, '#6a6a76'); v.box(4, 6, 1, 28, 26, 3, DARKW, seam=('x', 6))      # a stone kerb and an oak trapdoor set into the floor
    for y in (9, 22): v.box(4, y, 3, 28, y + 2, 4, IRON)                                  # two iron straps
    for x in (6, 25):
        for y in (9, 22): v.box(x, y, 4, x + 1, y + 1, 5, '#b4b4c0')
    v.box(14, 15, 3, 18, 18, 4, IRON); v.box(15, 14, 4, 17, 15, 6, IRON); v.box(15, 18, 4, 17, 19, 6, IRON); v.box(15, 14, 6, 17, 19, 7, IRON)      # the lifting ring
    v.cyl(26.5, 7.5, 1.4, 2, 8, BRASS); v.box(25, 6, 8, 28, 9, 12, '#f6dc8a', glow=True); v.box(25, 6, 12, 28, 9, 13, BRASS)      # a lantern on the kerb


def _sign(v, tier):
    """The sign over the shop door, plainer or grander. Drawn head-on only."""
    board = ('#a8824e', '#7a4a2e', '#5a2a3a', '#2f3f6a')[tier]; edge = (DARKW, DARKW, BRASS, BRASS)[tier]
    v.box(3, 7, 6, 29, 9, 20, edge); v.box(4, 8, 7, 28, 9, 19, board)
    v.paint('f', 12, 17, ['pppppp', 'pccccp', 'pccccp', 'pccccp', 'pccccp', 'pccccp', 'pppppp', 'pppppp'], {'p': PAPER, 'c': CARDS[tier]})      # a card, the trade's mark
    if tier >= 1: v.paint('f', 6, 14, ['g', 'g', 'g'], {'g': BRASS}); v.paint('f', 25, 14, ['g', 'g', 'g'], {'g': BRASS})
    if tier >= 2: v.box(2, 6, 20, 30, 10, 22, BRASS)
    if tier >= 3:
        for x in (2, 27): v.box(x, 7, 22, x + 3, 10, 26, '#f6dc8a', glow=True); v.box(x, 7, 26, x + 3, 10, 27, BRASS)
    for x in (6, 25): v.box(x, 8, 20 if tier < 2 else 22, x + 1, 9, 30, '#3a3a46')       # the irons it hangs from


for _t in range(4):
    _v = Vox(2, 1, 34); _sign(_v, _t); F[f'sign_{_t}'] = _v


@fixture('type_desk', 3, 1, 44)
def _(v):
    table(v, 2, 4, 46, 13, 12, DARKW, skirt=True)
    for x0 in (4, 18, 32):                                                              # drawers of type under the top, a brass pull on each
        for z in (3, 7): v.paint('f', x0, z + 2, ['kkkkkkkkkkkk', 'k....gg....k', 'kkkkkkkkkkkk'], {'k': shade(rgb(DARKW), -2), 'g': BRASS})
    for i in range(7): v.box(4, 5 + i, 12 + (6 - i) // 2, 24, 6 + i, 13 + (6 - i) // 2, WOOD)      # the type case, on a slope
    for gy in range(5, 12, 2):
        for gx in range(5, 23, 3): v.paint('t', gx, gy, ['l'], {'l': ('#b4b4c0', '#8a8a96', '#d8d8e0')[(gx + gy) % 3]})
    v.box(28, 6, 12, 40, 12, 13, '#3a3a46'); v.box(29, 7, 13, 39, 11, 14, PAPER); v.paint('t', 30, 8, ['cccccccc', '........', 'kkkkkk..'], {'c': CARDS[1], 'k': '#b8b0a0'})      # a proof on the stone
    v.cyl(43, 9, 1.6, 12, 14, '#2a2a32'); v.rod((43, 9, 14), (43, 6, 19), .6, DARKW)      # the ink roller, stood on end
    for x in (5, 43): v.box(x, 4, 12, x + 1, 5, 34, DARKW)                                # a line across the back with proofs pegged to dry
    v.box(5, 4, 33, 44, 5, 34, DARKW)
    for i, c in enumerate((CARDS[0], CARDS[2], CARDS[3], CARDS[4])):
        x = 9 + i * 9; v.box(x, 4, 24, x + 6, 5, 33, PAPER)
        for f in 'fb': v.paint(f, (x + 1) if f == 'f' else (48 - x - 5), 31, ['cccc', 'cccc', 'cccc', '....', 'kkk.'], {'c': c, 'k': '#b8b0a0'})


# ------------------------------------------------------------------ more of the shop floor: seven ways to sell besides the cases
ENAMEL, CREAM, STRIPE = '#3f6fa8', '#f4ecd8', '#d8483a'


@fixture('bargain_bin', 2, 1, 30)
def _(v):
    for lx in (3, 27):
        for ly in (4, 11): v.box(lx, ly, 0, lx + 2, ly + 2, 8, DARKW)                     # four legs
    v.box(2, 3, 7, 30, 14, 17, WOOD, seam=('x', 7)); v.cut(4, 5, 9, 28, 12, 17)           # an open trough
    v.box(2, 3, 16, 30, 14, 17, DARKW); v.cut(4, 5, 16, 28, 12, 17)                       # its rim
    r = random.Random(7)
    for i in range(7):                                                                    # loose cards, heaped anyhow, higher in the middle
        x = 4 + i * 3.3; z = 15 + (3 - abs(i - 3)) + r.randint(0, 1)
        v.box(x, 5 + r.randint(0, 1), 9, x + 3, 12 - r.randint(0, 1), z, PAPER)
        v.box(x + 1, 6, z, x + 3, 11, z + 1, CARDS[i % 5])
    v.box(24, 3, 17, 25, 4, 24, DARKW)                                                    # a ticket on a stick: per cent off, in red
    v.box(18, 3, 21, 30, 4, 30, STRIPE)
    for f in 'fb': v.paint(f, 20 if f == 'f' else 2, 28, ['ww.....w', 'ww....w.', '.....w..', '....w...', '...w..ww', '..w...ww'], {'w': '#fff6e0'})


@fixture('singles_binder', 2, 1, 34)
def _(v):
    v.box(4, 4, 0, 28, 13, 3, DARKW)                                                      # a plinth
    v.box(6, 5, 3, 26, 12, 15, WOOD, seam=('z', 6)); v.cut(8, 8, 5, 24, 12, 13)           # a cupboard, open at the front
    v.box(8, 7, 5, 24, 8, 13, shade(rgb(WOOD), -2))
    for i, c in enumerate(('#7a4a2e', '#2f5a8a', '#8a2a3a', '#3f6a48', '#7a4a2e', '#5a3a7a')): v.box(9 + i * 2.5, 8, 5, 11 + i * 2.5, 11, 12, c)      # spare binders on the shelf
    for i in range(6): v.box(3, 4 + i * 1.5, 15 + (5 - i), 29, 5.5 + i * 1.5, 16 + (5 - i), DARKW)      # a sloped top, like a lectern
    for i in range(6): v.box(5, 4 + i * 1.5, 16 + (5 - i), 27, 5.5 + i * 1.5, 17 + (5 - i), '#2f5a8a' if i in (0, 5) else CREAM)      # the open binder lying on it
    for i in range(1, 5):                                                                 # nine-pocket pages: three cards across each page
        z = 17 + (5 - i)
        for j in range(6): x = 6 + j * 3.4 + (1 if j > 2 else 0); v.box(x, 4 + i * 1.5, z, x + 2.4, 5.5 + i * 1.5, z + .6, CARDS[(i + j) % 5])
    v.box(15.5, 4, 16, 16.5, 13, 22, '#c8c0b0')                                           # the rings down the middle


@fixture('trade_counter', 3, 1, 44)
def _(v):
    table(v, 2, 4, 46, 13, 12, WOOD, skirt=True)
    v.paint('f', 17, 9, ['gggggggggggggg', 'g............g', 'g.kkk....kkk.g', 'g............g', 'gggggggggggggg'], {'g': BRASS, 'k': '#3a2a22'})
    v.box(5, 5, 12, 19, 12, 13, '#2f5a4a'); v.box(29, 5, 12, 43, 12, 13, '#7a2f3a')       # two baize trays: theirs on the green, yours on the red
    card_flat(v, 7, 6, 13, CARDS[1]); card_flat(v, 13, 6, 13, CARDS[3]); card_flat(v, 31, 6, 13, CARDS[0]); card_flat(v, 37, 6, 13, CARDS[2])
    v.box(21, 6, 12, 27, 11, 16, IRON); v.box(22, 7, 16, 26, 10, 17, BRASS)               # the cash box between them
    for x in (3, 44): v.box(x, 4, 12, x + 1, 5, 40, DARKW)                                # two posts and a board over the counter
    v.box(3, 4, 34, 45, 5, 42, DARKW); v.box(5, 4, 35, 43, 5, 41, CREAM)
    for f in 'fb': v.paint(f, 12, 40, ['....g...............g....', '...gg...............gg...', '..ggggggggg...ggggggggg..', '...gg...............gg...', '....g...............g....'], {'g': '#2f5a4a'})      # an arrow each way


@fixture('deck_table', 2, 2, 30)
def _(v):
    table(v, 5, 8, 27, 24, 11, DARKW)
    v.box(7, 10, 11, 25, 22, 12, FELT)                                                    # a playmat
    for i in range(3): card_flat(v, 9 + i * 5, 11, 12, CARDS[i]); card_flat(v, 9 + i * 5, 16, 12, CARDS[(i + 2) % 5])
    v.box(21, 18, 12, 25, 22, 15, CARDBACK); v.box(21, 18, 15, 25, 22, 16, PAPER)         # a deck, face down, and a pair of dice
    v.box(8, 20, 12, 10, 22, 14, '#f6f0e0'); v.box(11, 21, 12, 13, 23, 14, STRIPE)
    for sx, sy in ((16, 4), (16, 28)): v.cyl(sx, sy, 3.2, 5, 7, '#7a2f3a'); v.cyl(sx, sy, 1.2, 0, 5, DARKW); v.cyl(sx, sy, 2.6, 0, 1, DARKW)      # a stool on each side
    v.box(26, 9, 11, 27, 10, 28, DARKW)                                                   # a pennant at the corner: this table's deck
    v.box(18, 9, 21, 26, 10, 28, BRASS); v.box(18, 9, 21, 20, 10, 23, DARKW); v.cut(18, 9, 21, 19, 10, 22)
    for f in 'fb': v.paint(f, 20 if f == 'f' else 7, 26, ['.www.', 'wwwww', '.www.'], {'w': '#fff6c0'})


@fixture('snack_bar', 3, 1, 48)
def _(v):
    table(v, 2, 5, 46, 13, 12, PALE, skirt=True)
    for i in range(6): v.paint('f', 4 + i * 7, 9, ['rrrr', 'rrrr', 'rrrr', 'rrrr', 'rrrr', 'rrrr', 'rrrr'], {'r': STRIPE})      # a striped front
    for x in (3, 44): v.box(x, 5, 12, x + 1, 6, 38, DARKW)
    for i in range(4):                                                                    # a striped awning, sloping to the front
        for j in range(11): v.box(2 + j * 4, 4 + i * 3, 40 - i * 2, 6 + j * 4, 7 + i * 3, 42 - i * 2, STRIPE if j % 2 == 0 else CREAM)
    v.cyl(9, 9, 2.6, 12, 20, BRASS); v.cyl(9, 9, 1.2, 20, 22, DARKW); v.box(8, 11, 14, 10, 13, 15, IRON)      # a tea urn with its tap
    v.box(15, 7, 12, 27, 12, 13, '#d8d0c0')                                               # a tray of buns
    for i in range(3):
        for j in range(2): v.ell(17.5 + i * 3.6, 8.3 + j * 2.6, 13.6, 1.6, 1.2, 1.2, '#d89a4a')
    for i, c in enumerate(('#e85a6a', '#ffd04a', '#6ac86a')): v.cyl(31 + i * 4.4, 9, 1.7, 12, 18, '#d8eef8'); v.cyl(31 + i * 4.4, 9, 1.3, 13, 16, c); v.cyl(31 + i * 4.4, 9, 1.8, 18, 19, IRON)      # jars of sweets
    v.box(42, 7, 12, 45, 11, 15, CREAM, seam=('z', 1))                                    # a stack of cups


@fixture('preorder_desk', 2, 1, 44)
def _(v):
    v.box(3, 5, 0, 29, 13, 16, DARKW, seam=('x', 9)); v.box(2, 4, 16, 30, 14, 18, WOOD)   # a tall clerk's desk
    v.paint('f', 9, 13, ['gggggggggggggg', 'g............g', 'g.kk.kkkk.kk.g', 'g............g', 'gggggggggggggg'], {'g': BRASS, 'k': '#3a2a22'})
    v.box(5, 6, 18, 17, 12, 19, '#7a4a2e'); v.box(6, 7, 19, 16, 11, 20, PAPER); v.paint('t', 7, 8, ['kkkk.kkk', '........', 'kkk.kkkk'], {'k': '#b8b0a0'})      # the order book
    v.cyl(22, 10, 1.6, 18, 19, IRON); v.cyl(22, 10, .5, 19, 26, IRON)                     # a ticket spike, with tickets on it
    for i, c in enumerate(('#f6f0e0', '#ffe08a', '#f6f0e0')): v.box(20, 8.5, 20 + i * 1.5, 24, 11.5, 20.6 + i * 1.5, c)
    v.cyl(27, 7, 1.3, 18, 21, '#2a2a32'); v.rod((27, 7, 21), (28.5, 6, 27), .5, '#e8e0d0')      # ink and a pen
    for x in (3, 28): v.box(x, 4, 18, x + 1, 5, 42, DARKW)                                # a board behind: the orders waiting, pinned in rows
    v.box(3, 4, 26, 29, 5, 42, DARKW); v.box(5, 4, 28, 27, 5, 40, '#c8a070')
    for f in 'fb':
        for r in range(2):
            for c in range(4): v.paint(f, 6 + c * 5 + (r % 2), 39 - r * 6, ['pppp', 'pccp', 'pccp', 'pkkp'], {'p': PAPER, 'c': CARDS[(r * 2 + c) % 5], 'k': '#b8b0a0'})


@fixture('vending_machine', 1, 1, 40)
def _(v):
    v.box(2, 3, 0, 14, 13, 36, ENAMEL); v.box(1, 2, 0, 15, 14, 2, SLATE); v.box(1, 2, 34, 15, 14, 36, '#5a8ac8'); v.box(1, 2, 34, 15, 14, 35, SLATE)      # an enamelled cabinet on a dark plinth, with a paler lid
    v.box(2, 12, 30, 14, 13, 34, '#fff0b0', glow=True)                                    # a lit panel over the window
    v.box(3, 12, 12, 11, 13, 29, '#243040')                                               # the window: three rows of packs behind glass
    for r in range(3):
        for c in range(3): v.paint('f', 3 + c * 3 if c < 3 else 0, 27 - r * 6, ['ww', 'cc', 'cc', 'cc'], {'w': '#e8e8f0', 'c': PACKS[(r + c) % 5]})
    v.paint('f', 12, 27, ['g', 'g', '.', 'k', 'k', '.', 'k', 'k'], {'g': BRASS, 'k': '#1a1a22'})      # the coin slot and two buttons
    v.box(3, 12, 4, 13, 13, 9, '#1a1a22'); v.box(4, 13, 4, 12, 14, 5, IRON)               # the tray it drops into
    for f in 'lr':
        for z in (31, 32): v.paint(f, 3, z, ['wwwwwwwwww'], {'w': CREAM})      # a cream band round the sides
    v.paint('b', 4, 26, ['kkkkkkkk', 'k......k', 'k......k', 'k......k', 'kkkkkkkk'], {'k': '#2f5a8a'})      # the service hatch at the back


# ------------------------------------------------------------------ 0.92.0: shared parts for the machines below
BRICK, STONEW, CLAYP = ('clay', 3), ('stone_warm', 3), ('clay', 2)
HIDE, LEATHER = ('cloth_brown', 3), ('leather', 3)
OAK, PINEW, WALNUT, BARK = ('wood', 3), ('wood_light', 2), ('wood_dark', 2), ('bark', 3)
IRONM, STEELM = ('iron', 3), ('steel', 4)


def masonry(v, x0, y0, z0, x1, y1, z1, col, course=4, brick=8):
    """A block of brick or dressed stone: the block in `col`, its joints a step darker on every side that shows (courses `course` high,
    bricks `brick` long, every other course set half a brick over)."""
    v.box(x0, y0, z0, x1, y1, z1, col)
    j = mid(shade(col, -1)); X, Y, Z = np.meshgrid(np.arange(v.W), np.arange(v.D), np.arange(v.H), indexing='ij')
    inside = (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1) & (Z >= z0) & (Z < z1)
    row = (Z - z0) // course; hj = (Z - z0) % course == course - 1
    fb = inside & ((Y == y0) | (Y == y1 - 1)) & (hj | ((X - x0 + (row % 2) * (brick // 2)) % brick == brick - 1))
    lr = inside & ((X == x0) | (X == x1 - 1)) & (hj | ((Y - y0 + (row % 2) * (brick // 2)) % brick == brick - 1))
    v.m[(fb | lr) & (v.m >= 0) & (Z < z1 - 1)] = j


def flames(v, x0, x1, y, z0, z1, ph, hot=False):
    """A fire seen through a mouth: a bed of embers and two tongues of flame, the shapes moving from frame to frame (no random noise:
    each tongue is a clean shape of two or three tones)."""
    r = random.Random(ph * 7 + 3); w = x1 - x0
    v.box(x0, y, z0, x1, y + 1, z0 + 2, ('ember', 3), glow=True)                                  # the embers along the floor
    for i in range(3 if w > 9 else 2):
        cx = x0 + (i + .5) * w / (3 if w > 9 else 2) + r.choice((-1, 0, 1)); hgt = (z1 - z0) * (.85 if hot else .65) - r.choice((0, 1, 2))
        for z in range(z0 + 1, int(z0 + hgt)):
            k = (z - z0) / max(1, hgt); half = max(0.5, 2.2 * (1 - k) + (.6 if hot else 0))
            c = ('fire', 5) if k < .35 and hot else (('fire', 4) if k < .55 else ('fire', 3))
            v.box(int(round(cx - half)), y, z, int(round(cx + half)) + 1, y + 1, z + 1, c, glow=True)


# ------------------------------------------------------------------ 0.92.0: the smelter, the tannery, the loom and the crafting table, machines of their own
@fixture('smelter', 3, 1, 46, 8)
def _(v, ph=0):
    """A brick smelting furnace: a squat brick body on a stone plinth with a glowing arched mouth, a crucible of molten metal sunk in its
    shoulder beside a tapering chimney, leather bellows on a low frame at its side, and a mould of fresh bars cooling in front.
    Working: the bellows are pumped, and the fire and the metal flare white-hot as they blow."""
    gap = seq(ph, 6, 4, 1, 0, 1, 3, 5, 6); hot = gap <= 1
    v.box(2, 2, 0, 31, 15, 3, STONEW)                                                             # the plinth
    masonry(v, 3, 3, 3, 30, 14, 20, BRICK)                                                        # the body
    v.box(2, 2, 20, 31, 15, 22, STONEW)                                                           # the shoulder, a dressed stone slab
    masonry(v, 17, 4, 22, 28, 12, 32, BRICK, brick=6); masonry(v, 18, 5, 32, 27, 11, 40, BRICK, brick=6)      # the chimney, stepping in
    v.box(17, 4, 40, 28, 12, 42, ('iron', 2))                                                      # an iron cap on the stack
    v.cut(19, 6, 41, 26, 10, 42)                                                                   # (its flue)
    v.cyl(9.5, 8.5, 4.4, 20, 26, CLAYP); v.cyl(9.5, 8.5, 3.3, 25, 26, ('fire', 5 if hot else 4), glow=True)   # the crucible, full of metal
    v.box(9, 8, 25, 10, 9, 26, ('fire', 5), glow=True)
    v.cut(8, 11, 4, 25, 15, 14)                                                                     # the arched mouth
    for z, (a, b) in ((14, (9, 24)), (15, (11, 22)), (16, (13, 20))): v.cut(a, 11, z, b, 15, z + 1)
    v.box(8, 11, 3, 25, 14, 4, STONEW)                                                              # its sill
    for z, (a, b) in ((17, (12, 21)),): v.box(a, 12, z, b, 14, z + 1, STONEW)                       # the keystone course over it
    flames(v, 9, 24, 11, 4, 15, ph, hot)
    v.box(9, 10, 4, 24, 11, 16, ('ember', 1), glow=True)                                            # the back of the fire, dark red
    # the bellows: a low frame, the bottom board, pleated leather, the top board hinged at the nozzle end and its handle
    for x in (33, 44): v.box(x, 6, 0, x + 2, 10, 6, DARKW)
    v.box(32, 5, 6, 46, 11, 7, OAK)
    for x in range(34, 46):
        hz = 7 + gap * (x - 33) / 12.0
        if hz > 7.5: v.box(x, 6, 7, x + 1, 10, int(round(hz)), ('leather', 2), seam=('z', 2))
    tilt_slab(v, 32, 46, 5, 11, 7 + gap / 2.0, gap / 13.0, OAK)
    v.rod((45, 8, 8 + gap), (46.5, 8, 14 + gap), .8, DARKW); v.ell(46.5, 8, 14.6 + gap, 1.2, 1.2, 1.2, PINEW)
    v.rod((32, 8, 7), (29.5, 8, 9), .9, IRONM)                                                       # the nozzle, into the furnace's side
    v.box(33, 11, 0, 46, 15, 2, ('iron', 2))                                                         # the ingot mould, its bars cooling
    for i in range(3): v.box(34 + i * 4, 12, 2, 37 + i * 4, 14, 3, ('steel', 4))


@fixture('tannery', 3, 2, 44, 8)
def _(v, ph=0):
    """A tanner's corner: a hide laced into a tall stretching frame, a half-barrel vat of dark tanning liquor with a hide soaking over its
    rim, a fleshing beam with a hide thrown over it, and a pile of finished leather. Working: the two-handled scraper is pushed down the
    beam over the hide, lifted clear, and brought back for the next stroke."""
    # the stretching frame and its laced hide
    for x in (3, 25): v.box(x, 4, 0, x + 3, 7, 38, DARKW)
    v.box(3, 4, 35, 28, 7, 38, DARKW); v.box(3, 4, 3, 28, 7, 5, DARKW)
    for z in range(8, 33):
        k = (z - 8) / 24.0; half = 7.5 + 1.6 * np.sin(k * np.pi) - (2.5 if z in (8, 9, 31, 32) else 0)
        v.box(int(round(16 - half)), 5, z, int(round(16 + half)), 6, z + 1, HIDE)
    for z in range(10, 32, 4):                                                                        # the lacing, out to the posts
        for a, b in ((6, int(round(16 - 7.5 - 1.6 * np.sin((z - 8) / 24.0 * np.pi)))), (int(round(16 + 7.5 + 1.6 * np.sin((z - 8) / 24.0 * np.pi))), 25)):
            if b > a: v.box(a, 5, z, b, 6, z + 1, ('straw', 1))
    # the vat of liquor, a hide hanging over its rim
    v.cyl(38, 10, 7.6, 0, 13, OAK); v.cyl(38, 10, 7.9, 2, 3, IRONM); v.cyl(38, 10, 7.9, 9, 10, IRONM)
    v.cyl(38, 10, 6.4, 12, 13, ('bark_dark', 2)); v.cut(38 - 6, 10 - 3, 12, 38 + 6, 10 + 3, 13); v.cyl(38, 10, 6.4, 11, 12, ('bark_dark', 2))
    v.box(33, 15, 4, 40, 18, 13, HIDE); v.box(33, 11, 11, 40, 16, 13, HIDE)                           # the hide over the rim, down the front
    v.rod((41, 8, 11), (45, 4, 24), .8, PINEW)                                                          # a paddle left in it
    # the scraping table: a low, wide oak table with a hide spread out flat on it (0.92.0: a hide over a sloping beam read as an animal
    # from the side; flat on a table it reads as what it is from every side)
    table(v, 2, 18, 30, 31, 10, OAK, thick=3, leg=3)
    r_ = random.Random(4)
    for y in range(19, 30):
        k = (y - 19) / 10.0; half = 10.5 + 1.4 * np.sin(k * np.pi) - (2 if y in (19, 29) else 0) + r_.choice((0, 0, 1))
        v.box(int(round(16 - half)), y, 10, int(round(16 + half)), y + 1, 11, ('fur_cream', 2))                 # a fresh hide is pale
    v.box(9, 22, 10, 13, 25, 11, ('cloth_brown', 2), flat=True); v.box(19, 25, 10, 22, 27, 11, ('cloth_brown', 2), flat=True)          # darker patches of the hide
    # the two-handled scraper: drawn across the hide (frames 0-4), lifted (5) and carried back (6, 7)
    qx, lift = seq(ph, (9, 0), (12, 0), (15, 0), (18, 0), (21, 0), (19, 3), (14, 4), (10, 2))
    v.box(qx, 20, 11 + lift, qx + 1, 29, 12 + lift, ('steel', 4))
    for ey in (19.5, 29.5): v.rod((qx + .5, ey, 11.5 + lift), (qx - 1.5, ey + (1.5 if ey > 25 else -1.5), 14 + lift), .7, PINEW)
    if lift == 0 and ph > 0:
        for k in range(min(ph, 3)): v.box(qx - 2 - k * 3, 22 + k * 2, 11, qx - 1 - k * 3, 23 + k * 2, 12, ('cloth_brown', 3))       # scrapings left behind it
    # finished leather, stacked
    for i, (c, dx) in enumerate(((('leather', 2), 0), (('leather', 3), 1), (('leather', 2), -1), (('leather', 3), 0))):
        v.box(31 + dx, 21 + (i % 2), i * 2, 46 + dx, 29 - (i % 2), i * 2 + 2, c)


def floor_loom(v, ph, kind):
    """A floor loom: a tall frame, the warp running down from the top beam to the breast beam with the cloth woven so far, the reed across
    it and the shuttle thrown through the shed. kind 'mat': dark wood, a blue and gold playmat on it, a rolled mat on the floor in front.
    kind 'linen': pale pine, undyed linen, a bolt of it and a basket of fiber in front. Working: the shuttle is thrown across, the reed
    beats the weft down, the shed changes and the shuttle goes back."""
    sx = seq(ph, 9, 17, 25, 33, 36, 36, 28, 20, 12, 7); d = seq(ph, 0, 0, 0, 0, 3, 1, 0, 0, 0, 3); shed = 0 if ph < 5 else 1
    fw = DARKW if kind == 'mat' else PINEW
    cloth = (('cloth_blue', 3), ('cloth_blue', 2), ('rarity_mythic', 2)) if kind == 'mat' else (('cloth_white', 3), ('cloth_white', 2), ('straw', 3))
    for x in (4, 41): v.box(x, 8, 0, x + 3, 24, 3, fw); v.box(x, 10, 3, x + 3, 13, 36, fw); v.box(x, 19, 3, x + 3, 22, 20, fw)
    v.box(4, 10, 34, 44, 13, 37, fw); v.box(4, 19, 18, 44, 22, 20, fw)
    for i in range(16):
        y = 13 + i * 6 // 16; z = 33 - i
        v.box(8, y, z, 40, y + 1, z + 1, cloth[0] if (i % 5 or kind != 'mat') else cloth[2])
        if kind != 'mat' and i % 4 == 2: v.box(8, y, z, 40, y + 1, z + 1, cloth[1])
    for j, x in enumerate(range(9, 40, 4)): v.box(x, 13 + (j + shed) % 2, 30, x + 1, 14 + (j + shed) % 2, 34, ('cloth_white', 4))
    v.box(6, 15, 24 - d, 42, 16, 25 - d, PINEW if kind == 'mat' else OAK)
    for x in (10, 36): v.box(x, 15, 25 - d, x + 1, 16, 34, PINEW if kind == 'mat' else OAK)
    v.box(sx, 16, 21, sx + 5, 18, 22, BRASS); v.box(sx + 1, 16, 22, sx + 4, 18, 23, ('brass', 2))
    for x in (12, 20, 28): v.box(x, 22, 0, x + 6, 25, 1, fw)                                          # the treadles
    if kind == 'mat':
        v.box(10, 25, 0, 38, 29, 1, cloth[1]); v.box(10, 25, 1, 38, 29, 4, cloth[0]); v.box(10, 28, 1, 38, 29, 4, cloth[2])
        v.box(9, 24, 1, 10, 30, 4, shade(cloth[0], -1)); v.box(38, 24, 1, 39, 30, 4, shade(cloth[0], -1))
    else:
        v.xcyl(9, 30, 27, 2.6, 2.6, ('cloth_white', 3)); v.box(9, 24, 0, 30, 30, 1, ('cloth_white', 2))      # a bolt of linen
        v.cyl(37, 27, 4, 0, 5, ('straw', 2)); v.cyl(37, 27, 4.3, 2, 3, ('straw', 1)); v.ell(37, 27, 5, 3.2, 3.2, 1.6, ('cloth_white', 2))  # a basket of fiber


@fixture('mat_loom', 3, 2, 50, 10)
def _(v, ph=0): floor_loom(v, ph, 'mat')


@fixture('loom', 3, 2, 50, 10)
def _(v, ph=0): floor_loom(v, ph, 'linen')


@fixture('craft_table', 3, 1, 40, 4)
def _(v, ph=0):
    """A smith's crafting corner: an anvil on an oak stump, a heavy workbench with a vise at its end, tongs, hammers and a file hung on the
    board behind it, and armor in the making on the bench. Working: the hammer is lifted and brought down on the hot blade on the anvil."""
    v.cyl(8, 9, 4.8, 0, 9, BARK); v.cyl(8, 9, 4.4, 8, 9, ('wood', 4))                                  # the stump
    v.box(5, 7, 9, 12, 12, 11, ('iron', 2)); v.box(6, 8, 11, 11, 11, 13, ('iron', 2))                 # the anvil: foot, waist, face, horn
    v.box(3, 7, 13, 14, 12, 16, IRONM); v.box(1, 8, 13, 3, 11, 15, IRONM); v.box(0, 9, 14, 1, 10, 15, IRONM)
    v.box(5, 9, 16, 12, 10, 17, ('fire', 3), glow=True); v.box(12, 9, 16, 15, 10, 17, ('iron', 2))     # the blade on it, red-hot, its tang cooler
    hz, hx = seq(ph, (16, 9.5), (24, 10.5), (17, 9.5), (21, 10))
    v.box(int(hx) - 2, 9, hz + 1, int(hx) + 2, 11, hz + 4, ('iron', 2))                                  # the hammer's head and handle
    if ph == 0: v.rod((hx + 1.5, 10, hz + 2.5), (19, 11, 14), .7, OAK)                                   # at rest: its handle lies back on the bench
    else: v.rod((hx + 1.5, 10, hz + 2.5), (hx + 8, 12, hz + 5), .7, OAK)
    if ph == 2:
        for (sx_, sz_) in ((4, 18), (13, 19), (5, 20)): v.box(sx_, 9, sz_, sx_ + 1, 10, sz_ + 1, ('fire', 5), glow=True)   # sparks off the strike
    table(v, 16, 3, 47, 14, 13, OAK, thick=3, leg=3)
    v.box(18, 5, 4, 45, 12, 5, OAK)                                                                      # a shelf below: bar stock and a roll of leather
    for i in range(3): v.box(19 + i * 3, 6, 5, 21 + i * 3, 11, 6, ('steel', 3))
    v.xcyl(32, 42, 8.5, 7.5, 2.5, ('leather', 3))
    v.box(16, 3, 13, 47, 4, 31, WALNUT); v.box(16, 3, 31, 47, 4, 33, OAK)                                 # the tool board
    tools = {'i': ('iron', 3), 'w': OAK, 's': ('steel', 4), 'k': ('iron', 1)}
    v.paint('f', 19, 29, ['.ii.', 'iiii', '.ww.', '.ww.', '.ww.', '.ww.', '.ww.'], tools, lim=(0, 4))      # a hammer
    v.paint('f', 25, 29, ['i.i', 'i.i', '.i.', 'i.i', 'i.i', 'i.i', 'i.i', 'i.i'], tools, lim=(0, 4))      # tongs
    v.paint('f', 30, 29, ['s', 's', 's', 's', 's', 'w', 'w'], tools, lim=(0, 4))                           # a file
    v.paint('f', 33, 28, ['sssssss', 'sssssss', 'k.k.k.k'], tools, lim=(0, 4))                              # a saw blade
    v.paint('f', 42, 29, ['ii', 'ii', 'ww', 'ww', 'ww'], tools, lim=(0, 4))                                  # a small hammer
    v.ell(26, 9, 15, 3.4, 2.8, 2.4, STEELM); v.box(23, 8, 13, 30, 11, 15, STEELM)                           # a helmet, half made
    v.box(33, 6, 13, 38, 12, 14, ('leather', 3))                                                           # leather straps cut out
    v.box(42, 8, 13, 46, 13, 16, ('iron', 2)); v.box(41, 9, 16, 47, 12, 17, IRONM); v.rod((44, 13, 14.5), (44, 15.5, 14.5), .6, ('steel', 4))   # the vise


# ------------------------------------------------------------------ 0.92.0: stations whose models are different machines
MF = {}                                       # (name, model) -> that model's frames, for a station whose better models are other machines


def models(name, tw, th, h=56, frames=1, n=3):
    """0.92.0: a station whose models are different machines, as its work describes them (the alchemist's flasks, pumps and taps; the
    kitchen's hearth, iron range and steel range; the pack sealer's hand iron, belt and wrapping machine). The builder takes (v, ph, lvl)
    and draws model lvl; the better models are then finished as every station's are (iron-bound, master's: see the OFFLINE loop)."""
    def deco(fn):
        for lvl in range(1, n + 1):
            fr = []
            for ph in range(frames): v = Vox(tw, th, h); fn(v, ph, lvl); fr.append(v)
            if lvl == 1:
                F[name] = fr[0]
                if frames > 1: FR[name] = fr
            else: MF[(name, lvl)] = fr
        return fn
    return deco


def fill(v, x0, y0, x1, y1, z1, col, glow_top=False):
    """Liquid in glass: every glass cube in the box below z1 takes the liquid's colour; the glass above it stays clear. glow_top: the
    liquid's surface shines (a brew that glows)."""
    x0, y0, x1, y1, z1 = int(x0), int(y0), int(x1), int(y1), int(z1)
    sub = v.m[x0:x1, y0:y1, :z1]; msk = sub == mid(GLASS); sub[msk] = mid(col)
    if glow_top: v.glow[x0:x1, y0:y1, z1 - 1] |= msk[:, :, z1 - 1]


def steam(v, cx, cy, z0, ph, n=2):
    """Steam off a pot or a flask: soft puffs that rise and spread from the mouth, the first always touching it."""
    for i in range(n):
        k = (ph + i * 4) % 8; z = z0 + 1 + k * .8; r = 1.1 + k * .1
        v.ell(cx + (-.6, 0, .6, 0)[k % 4], cy, z, r, r * .8, r * .8, ('neutral', 6 if k < 5 else 5))


def burner(v, cx, cy, z0, ph):
    """A brass spirit burner, its flame moving: a body, a collar, and a two-tone flame (no noise)."""
    v.cyl(cx, cy, 2.2, z0, z0 + 3, BRASS); v.cyl(cx, cy, 1.1, z0 + 3, z0 + 4, ('brass', 2))
    fh = seq(ph, 3, 4, 3, 2, 4, 3, 2, 3); sw = seq(ph, 0, 0, 1, 0, 0, -1, 0, 0)
    for j in range(fh):
        x = cx - 1 + (sw if j >= 2 else 0); w = 2 if j < fh - 1 else 1
        v.box(x, cy, z0 + 4 + j, x + w, cy + 1, z0 + 5 + j, ('fire', 4) if j < 2 else ('fire', 3), glow=True)


@models('alchemist', 3, 1, 40, 8)
def _(v, ph=0, lvl=1):
    """The alchemist's bench, in the three models its work describes. 1, by hand: a round flask on a ring stand over a spirit burner,
    measuring glasses ruled with their marks, a rack of tubes and a mortar. 2, pumps: three tall bottles, each with a brass hand pump
    whose glass pipe runs to the mixing flask. 3, taps: four copper tanks on a shelf, a tap under each pouring into a ruled glass.
    Working: the brew bubbles and steams over the flame; the pumps are pushed down in turn and a drop runs down the pipe; the taps pour
    and are shut, one by one, as each glass reaches its mark."""
    table(v, 2, 3, 46, 13, 12, DARKW); v.box(4, 5, 4, 44, 11, 5, DARKW)                            # the bench, a shelf low down
    for cx, c in ((7, ('clay', 3)), (12, ('cloth_white', 2)), (17, ('magic_green', 1)), (36, ('magic_red', 1)), (41, ('cloth_white', 2))):
        v.cyl(cx, 8, 1.8, 5, 9, c); v.cyl(cx, 8, 1, 9, 10, ('wood_dark', 3))                         # stoppered jars on it
    white = {'w': ('cloth_white', 4)}
    if lvl == 1:
        for lx, tx in ((6.5, 7.5), (15.5, 14.5)): v.rod((lx, 8, 12), (tx, 8, 20.5), .6, IRONM)     # the ring stand's legs
        v.cyl(11, 8, 4.2, 20, 21, IRONM)                                                              # its ring
        burner(v, 11, 8, 12, ph)
        v.ell(11, 8, 24.5, 4.4, 4, 4.2, GLASS); v.cyl(11, 8, 1.3, 27, 33, GLASS); v.cyl(11, 8, 1.8, 32, 33, GLASS)   # the flask
        fill(v, 6, 3, 17, 13, 28, ('magic_violet', 2), glow_top=True)
        for b in range(3): v.paint('f', 9 + (b * 2 + ph // 3) % 5, 21 + (ph + b * 3) % 6, ['w'], white)   # bubbles rising
        for cx, lv, mk, c in ((20, 21, 22, ('magic_green', 2)), (24.5, 19, 21, ('magic_red', 2)), (29, 22, 22, ('magic_blue', 2))):
            v.cyl(cx, 8, 2.2, 12, 13, GLASS); v.cyl(cx, 8, 1.6, 13, 24, GLASS); fill(v, cx - 3, 5, cx + 3, 11, lv, c)
            v.paint('f', int(cx) - 1, mk, ['ww'], white)                                               # each glass ruled with its mark
        v.box(33, 6, 12, 42, 10, 13, ('wood', 3)); v.box(33, 6, 16, 42, 10, 17, ('wood', 3))           # a rack of tubes
        for x in (33, 41): v.box(x, 6, 12, x + 1, 10, 17, ('wood', 3))
        for j, c in enumerate((('magic_gold', 2), ('magic_teal', 2), ('magic_red', 2), ('magic_green', 2))):
            x = 35 + j * 2; v.cyl(x, 8, .8, 13, 21, GLASS); fill(v, x - 1, 7, x + 1, 9, 19 + j % 2, c)
        v.cyl(44.5, 9, 2, 12, 15, ('stone', 4)); v.cyl(44.5, 9, 1.2, 14, 15, ('stone', 2)); v.rod((44.5, 9, 14), (46, 8, 19), .7, ('wood', 3))   # a mortar and pestle
        return
    if lvl == 2:
        cols = (('magic_red', 2), ('magic_green', 2), ('magic_blue', 2)); act = ph // 2 if ph % 2 == 1 else -1      # the pump being pushed
        v.rod((7, 5, 31), (37, 5, 31), .7, GLASS); v.rod((37, 5, 31), (37, 7.5, 28), .7, GLASS)         # the glass pipe to the flask
        for i, (cx, c) in enumerate(zip((7, 15, 23), cols)):
            v.cyl(cx, 8, 3.2, 12, 23, GLASS); v.ell(cx, 8, 23, 3.2, 3.2, 1.8, GLASS); v.cyl(cx, 8, 1.2, 24, 26, GLASS)   # a tall bottle
            fill(v, cx - 4, 4, cx + 4, 13, 24 - i, c)
            v.cyl(cx, 8, 1.6, 26, 30, BRASS); v.rod((cx, 7, 29), (cx + 1.5, 5, 31), .7, BRASS)          # its pump, piped to the glass
            up = 0 if i == act else 3
            v.rod((cx, 8, 30), (cx, 8, 31 + up), .6, ('steel', 4)); v.box(cx - 2, 7, 31 + up, cx + 3, 9, 32 + up, DARKW)   # plunger and handle
            if i == act: v.box(cx + 3 + 4 * (ph % 4 == 3), 4, 31, cx + 5 + 4 * (ph % 4 == 3), 6, 32, c)    # the measure it sent, in the pipe
        v.cyl(37, 8, 4.4, 18, 19, IRONM)
        for lx, tx in ((32.5, 33.5), (41.5, 40.5)): v.rod((lx, 8, 12), (tx, 8, 18.5), .6, IRONM)
        burner(v, 37, 8, 12, ph)
        v.ell(37, 8, 23, 4.8, 4.4, 4.6, GLASS); v.cyl(37, 8, 1.4, 26, 29, GLASS)                       # the mixing flask
        fill(v, 32, 3, 43, 13, 26, ('magic_violet', 2), glow_top=True)
        for b in range(3): v.paint('f', 35 + (b * 2 + ph // 3) % 5, 20 + (ph + b * 3) % 4, ['w'], white)
        v.cyl(44.5, 9, 1.6, 12, 17, ('cloth_white', 2)); v.cyl(44.5, 9, .9, 17, 18, ('wood_dark', 3))      # a jar of measures used
        return
    # 3: four copper tanks on a shelf, a tap under each over a ruled glass
    for x in (2, 44): v.box(x, 3, 12, x + 2, 7, 27, DARKW)                                           # the shelf's two posts
    v.box(2, 3, 25, 46, 10, 27, DARKW)                                                               # the shelf
    for i, (cx, c, mk) in enumerate(zip((9, 19, 29, 39), (('magic_red', 2), ('magic_green', 2), ('magic_blue', 2), ('magic_gold', 2)), (17, 19, 16, 18))):
        v.cyl(cx, 6.5, 3.4, 27, 36, ('copper', 3)); v.cyl(cx, 6.5, 3.7, 36, 37, ('copper', 2))            # a tank: straight sides, a lidded top
        for z in (28, 34): v.cyl(cx, 6.5, 3.6, z, z + 1, BRASS)                                       # two brass bands
        v.cyl(cx, 6.5, 1.2, 37, 38, BRASS); v.box(cx, 9, 29, cx + 1, 10, 34, ('copper', 2))            # a filler cap, a seam down its front
        v.box(cx, 7, 22, cx + 1, 9, 25, BRASS); v.box(cx, 8, 21, cx + 1, 11, 22, BRASS)                # its pipe down, and the spout
        shut = i + 3; lev = int(round(13 + (mk - 13) * min(1.0, ph / shut)))
        if ph < shut:
            v.box(cx, 9, 23, cx + 1, 10, 26, BRASS)                                                  # the tap's lever, up: open
            v.box(cx, 10, lev, cx + 1, 11, 21, c)                                                    # the stream
        else: v.box(cx - 1, 9, 23, cx + 2, 10, 24, BRASS)                                            # turned down: shut
        v.cyl(cx + .5, 10, 2.4, 12, 13, GLASS); v.cyl(cx + .5, 10, 2, 13, 20, GLASS)                     # the ruled glass under it
        fill(v, cx - 3, 7, cx + 4, 13, lev, c, glow_top=True)
        v.paint('f', cx - 1, mk, ['ww'], white)                                                     # its mark
        v.paint('f', cx - 1, mk - 1, ['..'], white)


@models('kitchen', 3, 1, 44, 8)
def _(v, ph=0, lvl=1):
    """The Staff Kitchen, in the three models its work describes, each with a prep table at its side. 1: an open hearth: a raised stone
    hearth with a log fire, a pot hung over it from an iron crane, a brick chimney breast behind. 2: an iron range (0.88's stove). 3: a
    steel range: twin enamel ovens with lit windows, a row of brass dials, a stockpot and a pan on the hob under a steel hood.
    Working: the fire moves, the pot steams and its ladle goes round (the pan sizzles), and the knife chops on the board."""
    if lvl == 2: stove(v, ph); return
    d = seq(ph, 0, 2, 0, 2, 0, 2, 0, 2)                                                              # the knife, chopping
    if lvl == 1:
        masonry(v, 2, 4, 0, 30, 15, 8, STONEW, course=4, brick=7)                                    # the raised hearth
        v.box(1, 4, 8, 31, 15, 9, ('stone_warm', 4))
        masonry(v, 3, 1, 9, 29, 5, 30, BRICK)                                                        # the chimney breast
        v.box(2, 1, 30, 30, 7, 32, STONEW); masonry(v, 7, 1, 32, 25, 5, 44, BRICK, brick=6)          # its mantel, and the stack
        v.box(8, 6, 9, 23, 13, 10, ('ember', 1), glow=True)                                         # the bed of embers
        r = random.Random(ph * 11 + 7)                                                               # three tongues of flame, never the same twice
        for i, cx in enumerate((10.5, 15.5, 20.5)):
            hgt = (9, 12, 8)[i] + r.choice((-2, -1, 0, 1)); sway = r.choice((-1, 0, 1))
            for j in range(hgt):
                k = j / hgt; half = max(.5, 2.4 * (1 - k) ** .8); x = cx + (sway if k > .5 else 0)
                c = ('fire', 5) if k < .25 and i == 1 else (('fire', 4) if k < .6 else ('fire', 3))
                v.box(int(round(x - half)), 9, 10 + j, int(round(x + half)), 10, 11 + j, c, glow=True)
        v.rod((9, 11.5, 10.6), (22, 7.5, 11.4), 1.3, ('bark', 3)); v.rod((22, 11.8, 10.6), (9, 7.8, 11.4), 1.3, ('bark', 2))   # two logs, crossed
        v.box(27, 8, 9, 28, 10, 29, IRONM); v.rod((27.5, 9, 28.5), (14.5, 9, 28.5), .7, IRONM)       # the crane: post and arm
        v.rod((27.5, 9, 22), (21.5, 9, 28.5), .6, IRONM); v.rod((14.5, 9, 28.5), (14.5, 9, 25), .5, ('iron', 2))
        v.ell(14.5, 9, 19, 4.6, 4, 4, ('iron', 2)); v.cut(9, 4, 21, 20, 14, 24)                      # the pot, hung on it
        v.cyl(14.5, 9, 4.3, 20, 21, ('iron', 3)); v.cyl(14.5, 9, 3.4, 20, 21, ('clay', 4))
        for sx in (10.2, 18.8): v.rod((sx, 9, 20.5), (14.5, 9, 25), .5, ('iron', 2))
        a = ph * np.pi / 4; v.rod((14.5 + np.cos(a) * 2, 9 + np.sin(a) * 1.5, 20.5), (14.5 + np.cos(a) * 4.4, 9 + np.sin(a) * 3, 27), .7, ('wood', 3))
        steam(v, 14.5, 9, 22, ph)
        table(v, 32, 4, 46, 13, 12, PINEW); v.box(33, 5, 3, 45, 12, 4, PINEW)                        # the prep table, a shelf under it
        v.ell(36.5, 8.5, 6.5, 2.8, 2.5, 3, ('cloth_white', 2)); v.cyl(36.5, 8.5, .9, 9, 10, ('straw', 2))   # a sack of flour
        v.cyl(42, 8.5, 2.6, 4, 7, ('straw', 2)); v.ell(41.5, 8, 7.5, 1.4, 1.4, 1.2, ('wheat', 4)); v.ell(43, 9, 7.6, 1.3, 1.3, 1.1, ('wheat', 3))   # onions in a basket
    else:
        v.box(2, 3, 0, 32, 14, 1, ('iron', 1)); v.box(2, 3, 1, 32, 14, 16, ('steel', 3))           # 3: the steel range: plinth and body
        v.box(1, 2, 16, 33, 15, 17, ('steel', 4))                                                    # the hob plate
        for x0 in (4, 18):                                                                            # twin ovens, enamel doors, lit windows
            v.box(x0, 14, 3, x0 + 12, 15, 12, ('cloth_navy', 2)); v.box(x0 + 2, 14, 5, x0 + 10, 15, 9, ('light_warm', 1), glow=True)
            v.box(x0 + 1, 15, 10, x0 + 11, 16, 11, BRASS)
        for i in range(4): v.box(5 + i * 7, 14, 13, 7 + i * 7, 15, 15, BRASS)                         # the dials
        v.box(2, 1, 17, 32, 3, 32, ('steel', 2)); v.rod((3, 3.5, 29), (31, 3.5, 29), .6, BRASS)        # the splashback and its rail
        for x, ln in ((6, 6), (12, 4), (29, 5)): v.rod((x, 3.5, 29), (x, 3.5, 29 - ln), .5, ('steel', 4))   # spoons and a ladle hung on it
        v.box(2, 1, 32, 32, 8, 35, ('steel', 3)); v.cyl(17, 4, 2.4, 35, 44, ('steel', 3))             # the hood and its flue
        rat = seq(ph, 0, 0, 1, 0, 0, 1, 0, 0)
        v.cyl(10, 8, 3.8, 17, 25, ('steel', 4)); v.cyl(10, 8, 4, 25 + rat, 26 + rat, ('steel', 5)); v.cyl(10, 8, .8, 26 + rat, 27 + rat, ('iron', 1))   # the stockpot, its lid rattling
        steam(v, 10, 8, 26, ph)
        v.cyl(23, 9, 3.6, 17, 19, ('steel', 1)); v.rod((26, 11, 18.5), (30, 14, 18.5), .7, ('steel', 1))  # the pan, and what sizzles in it
        for j, (fx, fy) in enumerate(((21, 8), (23.5, 10), (25, 7.5))):
            v.box(fx + (ph + j) % 2 * .5, fy, 19, fx + 1.5, fy + 1, 20, ('cloth_orange', 3) if j != 1 else ('wheat', 4))
        v.box(34, 4, 0, 46, 13, 11, ('cloth_navy', 2)); v.box(33, 3, 11, 47, 14, 12, ('steel', 4))   # the prep counter, enamel and steel
        v.paint('f', 35, 9, ['k..........k'] + ['k.....k....k'] * 6 + ['kkkkkkkkkkkk'], {'k': ('cloth_navy', 1)})
    v.box(34, 6, 12, 42, 11, 13, ('wood', 4))                                                        # the board, a carrot cut, the knife
    for i in range(3): v.box(34.5 + i * 1.5, 8, 13, 35.5 + i * 1.5, 9, 14, ('cloth_orange', 3))
    v.rod((37.5, 10, 13.5), (41.5, 10.5, 13.5), .8, ('cloth_orange', 3)); v.ell(44.5, 8.5, 14, 1.8, 1.8, 1.6, ('leaf', 4))
    v.box(37, 7, 13 + d, 40, 8, 15 + d, STEELM); v.rod((40, 7.5, 14 + d), (42.5, 7.5, 15 + d), .7, ('wood_dark', 2))


@models('pack_sealer', 3, 1, 40, 8)
def _(v, ph=0, lvl=1):
    """The pack sealer, in the three models its work describes. 1, by hand: a sealing iron heated on a little stove and run along the
    seam of a pack on a felt mat. 2: a belt carries the packs under a pair of heated jaws that come down on each seam. 3: a wrapping
    machine: cards go in at the hopper on top, film runs off a roll at the back, the sealed packs slide down a chute into the crate.
    Working: the iron runs along the seam; the belt moves on, stops, and the jaws come down; the roll turns and packs come down the chute."""
    pk = PACKS[0]; foil = '#e8e8f0'
    if lvl == 1:
        table(v, 2, 3, 38, 13, 12, PINEW); v.box(4, 5, 3, 36, 11, 4, PINEW)                          # the bench, a shelf under it
        v.xcyl(6, 16, 8, 5.6, 1.6, ('silver', 3)); v.box(20, 5, 4, 30, 11, 8, ('wood', 4))            # a roll of film, a box of cards
        v.box(3, 5, 12, 11, 11, 17, ('iron', 2)); v.box(2, 4, 17, 12, 12, 18, ('iron', 3))            # the little stove that heats the iron
        v.paint('f', 4, 15, ['kkkkkk', 'kkkkkk', 'kkkkkk'], {'k': ('iron', 1)})
        v.paint('f', 5, 14, ['oyoy'], {'o': ('ember', 3), 'y': ('fire', 4)}, glow=True)
        v.box(13, 5, 12, 33, 12, 13, FELT)                                                            # the felt mat, and the pack on it
        v.box(16, 6, 13, 30, 11, 14, pk)
        ix, iz = seq(ph, (5, 18), (15, 14), (18, 14), (21, 14), (24, 14), (26, 14), (27, 16), (12, 20))
        sealed = seq(ph, 16, 16, 19, 22, 25, 28, 30, 30)
        if sealed > 16: v.box(16, 6, 13, sealed, 7, 14, foil)                                       # the seam, sealed as far as the iron has gone
        v.box(ix, 6, iz, ix + 4, 8, iz + 1, STEELM); v.box(ix, 6, iz + 1, ix + 4, 8, iz + 2, ('iron', 2))   # the iron: sole, body, handle
        for hx in (ix, ix + 3): v.box(hx, 7, iz + 2, hx + 1, 8, iz + 4, ('iron', 2))
        v.box(ix, 7, iz + 4, ix + 4, 8, iz + 5, ('wood', 3))
        for j in range(3): v.box(33, 6, 12 + j, 37, 10, 13 + j, (PAPER, CARDS[1], PAPER)[j])          # cards waiting
        v.box(39, 4, 0, 47, 12, 7, ('wood', 4)); v.cut(40, 5, 3, 46, 11, 7)                           # the crate of sealed packs
        for i in range(2):
            for j in range(2): booster(v, 40 + i * 2.6, 5 + j * 3, 3, PACKS[(i + j * 2) % 5])
        return
    if lvl == 2:
        for x in (3, 37): v.box(x, 5, 0, x + 2, 12, 8, IRONM)                                        # the belt: legs, frame, end rollers
        v.box(2, 5, 7, 40, 12, 9, ('iron', 2))
        for x in (4, 38): v.ycyl(5, 12, x, 9.5, 1.6, ('steel', 3))
        v.box(4, 5, 10, 38, 12, 11, ('coal', 2))
        sh = seq(ph, 0, 4, 8, 12, 0, 0, 0, 0)                                                        # it moves on, then stops for the jaws
        for x in range(4, 38):
            if (x - sh) % 4 == 0: v.box(x, 5, 10, x + 1, 12, 11, ('coal', 3))
        for k in range(-1, 3):
            px = 3 + 16 * k + (sh if ph < 4 else 16)
            if px < 2 or px + 5 > 39: continue
            v.box(px, 6, 11, px + 5, 11, 13, pk)
            if px > 19 or (px == 19 and ph in (6, 7)) or (px == 19 and ph == 0):
                v.box(px, 6, 11, px + 1, 11, 13, foil); v.box(px + 4, 6, 11, px + 5, 11, 13, foil)   # crimped ends: sealed
        for x in (17, 26): v.box(x, 3, 9, x + 2, 5, 30, IRONM)                                       # the jaws' frame
        v.box(17, 3, 28, 28, 9, 31, IRONM)
        down = ph in (5, 6); jz = 13 if down else 20
        v.rod((22.5, 8, jz + 3), (22.5, 8, 28), .8, ('steel', 4))
        v.box(18, 6, jz, 27, 11, jz + 3, STEELM); v.box(18, 6, jz, 27, 11, jz + 1, ('fire', 4) if down else ('iron', 2), glow=down)
        v.box(29, 12, 0, 32, 15, 9, ('iron', 2)); v.box(29.5, 13, 9, 31.5, 15, 10 - down, ('cloth_red', 3))   # the stamp button, pushed
        v.box(41, 4, 0, 48, 12, 8, ('wood', 4)); v.cut(42, 5, 3, 47, 11, 8)                           # the crate at the belt's end
        for i in range(2):
            for j in range(2): booster(v, 42 + i * 2.2, 5 + j * 3, 3, PACKS[(i + j * 2 + 1) % 5])
        return
    # 3: the wrapping machine
    v.box(3, 3, 0, 33, 14, 1, ('iron', 1)); v.box(3, 3, 1, 33, 14, 22, ('iron', 2)); v.box(2, 2, 22, 34, 15, 23, ('iron', 4))
    for z in range(23, 31):                                                                          # the hopper, widening upward
        w = 3 + (z - 23) * .45; v.box(10 - w, 5, z, 10 + w, 12, z + 1, ('iron', 3))
    v.cut(7, 6, 27, 13, 11, 31); v.box(7, 6, 26, 13, 11, 27, PAPER); v.paint('t', 8, 7, ['cccc', 'cccc'], {'c': CARDS[1]}, lim=(26, 27))   # cards in it
    for x in (18, 31): v.box(x, 2, 23, x + 1, 4, 31, ('iron', 4))                                    # the film roll on its brackets, turning
    v.xcyl(19, 31, 3, 28, 3.2, ('silver', 3)); roll_mark(v, 19, 31, 3, 28, 3.3, ph * np.pi / 4, ('silver', 1))
    v.box(19, 6, 23, 31, 7, 26, ('silver', 4))
    v.box(6, 14, 7, 28, 15, 19, ('iron', 4)); v.box(7, 14, 8, 27, 15, 18, ('slate', 1))               # a window on the works
    px = 8 + ph * 2; v.box(px, 14, 11, px + 4, 15, 15, pk, flat=True); v.box(px, 14, 15, px + 4, 15, 16, foil, flat=True)
    v.paint('f', 29, 19, ['g.a'], {'g': ('magic_green', 3), 'a': ('fire', 4 if ph % 2 else 2)}, glow=True)   # its lamps: running, and the beat
    for face in 'lr': v.paint(face, 4, 12, ['kkkkkk', '......', 'kkkkkk', '......', 'kkkkkk'], {'k': ('iron', 1)})
    tilt_slab(v, 33, 41, 5, 11, 10, -.5, ('iron', 4))                                                 # the chute, and the crate under its end
    for k in range(2):
        t = ((ph + k * 4) % 8) / 8.0; x = 33 + t * 7; z = round(10 + (x + 2 - 37) * -.5) + 1
        v.box(x, 6, z, x + 4, 10, z + 1, pk); v.box(x, 6, z, x + 1, 10, z + 1, foil)
    v.box(40, 4, 0, 48, 12, 7, ('wood', 4)); v.cut(41, 5, 3, 47, 11, 7)
    for i in range(2):
        for j in range(2): booster(v, 41 + i * 2.6, 5 + j * 3, 3, PACKS[(i + j * 2 + 2) % 5])


LIGHT_KIND = {'kitchen': 'hearth', 'smelter': 'hearth', 'alchemist': 'magic', 'holo_printer': 'magic', 'lamp': 'lamp', 'brazier': 'candle',
              'fountain': 'crystal', 'vending_machine': 'window', 'grading_desk': 'lamp', 'master_press': 'magic', 'town_hall': 'lamp',
              'library': 'candle', 'museum': 'lamp', 'tavern': 'candle', 'appraisal_desk': 'lamp', 'craft_table': 'hearth',
              'snack_bar': 'lamp', 'foil_stamp': 'hearth', 'sign_3': 'lamp', 'pack_sealer': 'candle', 'imbue_altar': 'magic'}


# ------------------------------------------------------------------ the better models: plain, iron-bound, master's
OFFLINE = ['lumber_camp', 'quarry', 'farm', 'sleeve_cutter', 'binder_bench', 'mat_loom', 'loom', 'kitchen', 'workshop', 'alchemist', 'pack_sealer', 'restoration_table', 'mail_desk',
           'market_stall', 'goods_rack', 'appraisal_desk', 'auction_block', 'cellar_hatch', 'smelter', 'tannery', 'craft_table',
           'bargain_bin', 'singles_binder', 'trade_counter', 'deck_table', 'snack_bar', 'preorder_desk', 'vending_machine']
WOODS = ('wood_light', 'wood', 'wood_dark', 'bark', 'straw')
GREYS = ('iron', 'slate', 'stone', 'coal', 'cloth_gray')


def better(v, lvl):
    """The same station, better made (0.92.0). Iron-bound (model 2): pine and oak become seasoned oak, every corner capped and every foot
    shod in iron. Master's (model 3): dark walnut, its corners, feet and the front edge of every top in brass, its castings enamelled deep
    blue and its bright work in steel."""
    o = v.copy()
    if lvl == 2: o.recolor({'wood_light': 'wood'})
    else:
        o.recolor({'wood_light': 'wood_dark', 'wood': 'wood_dark', 'straw': 'wood_light'})
        dark = [i for i, (r, t) in enumerate(MATS) if r in ('iron', 'slate', 'coal') and t <= 2]
        for i in dark: o.m[o.m == i] = mid(('cloth_navy', min(4, MATS[i][1] + 1)))
        for i in [i for i, (r, t) in enumerate(MATS) if r == 'iron' and t >= 3]: o.m[o.m == i] = mid(('steel', MATS[i][1]))
    metal = mid(('iron', 3) if lvl == 2 else ('brass', 4))
    on = o.m >= 0; woodm = np.isin(o.m, [i for i, (r, t) in enumerate(MATS) if r in WOODS]) & ~o.glow
    ex = np.zeros_like(on); ey = np.zeros_like(on)
    ex[1:-1] = ~on[:-2] | ~on[2:]; ex[0] = True; ex[-1] = True
    ey[:, 1:-1] = ~on[:, :-2] | ~on[:, 2:]; ey[:, 0] = True; ey[:, -1] = True
    up = np.zeros_like(on); up[:, :, :-1] = on[:, :, 1:]
    Z = np.arange(o.H)[None, None, :]
    corner = woodm & ex & ey
    cap = corner & (~up | np.roll(~up, -1, axis=2)) & (Z >= 4)
    shoe = corner & (Z < 2)
    o.m[cap | shoe] = metal
    fr = np.zeros_like(on); fr[:, :-1, :] = on[:, 1:, :]
    if lvl == 3:                                                          # a brass edge along the front of every wooden top
        edge = woodm & ~up & ~fr & (Z >= 6)
        o.m[edge] = metal
    else:                                                                 # iron straps across every tall wooden front: low, and high
        face = woodm & ~fr
        for x in range(o.W):
            for y in range(o.D):
                col = face[x, y]; z = 0
                while z < o.H:
                    if not col[z]: z += 1; continue
                    z1 = z
                    while z1 < o.H and col[z1]: z1 += 1
                    if z1 - z >= 7: o.m[x, y, z + 2] = metal; o.m[x, y, z1 - 3] = metal
                    z = z1
    return o


def lamp_spot(frames):
    """Where a master's lamp can stand on a station: a flat top at least 3 x 3 cubes, clear above in every frame of its work, as far back
    and to the right as it can be (behind what the station is doing). None if there is no such place."""
    hm = None
    for f in frames:
        on = f.m >= 0; zz = np.where(on, np.arange(f.H)[None, None, :], -1).max(axis=2)
        hm = zz if hm is None else np.maximum(hm, zz)
    best = None; W, D = hm.shape
    for x in range(2, W - 3):
        for y in range(2, D - 3):
            h = hm[x, y]
            if h < 8 or h > 30: continue
            blk = hm[x - 1:x + 2, y - 1:y + 2]
            if (blk != h).any(): continue
            if (hm[max(0, x - 3):x + 4, max(0, y - 2):y + 3] > h).any(): continue                          # nothing standing right beside it
            sc = x * 1.0 - y * 1.6 + h * .4
            if best is None or sc > best[0]: best = (sc, x, y, int(h) + 1)
    return None if best is None else best[1:]


def master_lamp(v, at):
    """0.92.0: the master's model of a station has a brass lamp with a green glass shade on its bench, lit: a better station is a lit one."""
    x, y, z = at
    v.cyl(x + .5, y + .5, 1.6, z, z + 1, ('brass', 4)); v.box(x, y, z + 1, x + 1, y + 1, z + 6, ('brass', 4))
    v.box(x - 3, y - 1, z + 6, x + 4, y + 2, z + 8, ('cloth_green', 3)); v.box(x - 2, y, z + 5, x + 3, y + 2, z + 6, ('light_warm', 2), glow=True)


for _n in OFFLINE:
    for _l in (2, 3):
        _src = MF.get((_n, _l)) or [F[_n]] + FR.get(_n, [])[1:]                          # a station drawn model by model starts from that model
        _fr = [better(f, _l) for f in _src]
        F['%s@%d' % (_n, _l)] = _fr[0]
        if _n in FR: FR['%s@%d' % (_n, _l)] = _fr
        _spot = None if _l < 3 or _n in ('smelter', 'kitchen', 'farm', 'quarry', 'lumber_camp') else lamp_spot(_src)      # no lamp on a stove or a furnace
        if _spot is not None:
            for _f in _fr: master_lamp(_f, _spot)
            LIGHT_KIND.setdefault('%s@3' % _n, 'lamp')


# ------------------------------------------------------------------ what gives off light, and how
def light_of(name, info, img):
    """The light a picture gives off, as atlas fields: its kind, and the middle of what glows in it, in the picture's pixels."""
    if 'glow' not in info: return {}
    base = name.split('@')[0]; kind = LIGHT_KIND.get(name, LIGHT_KIND.get(base))
    if kind is None: return {}
    gx, gy, n = info['glow']; gy -= info.get('top', 0)
    return {'light': kind, 'lx': int(round(gx)), 'ly': int(round(gy))}                    # where the glow is, in the picture (Town.fix_light)


# ------------------------------------------------------------------ drawing, packing and writing
def pack(only=None):
    """Every view of every fixture (and every frame of a machine that moves): {key: (picture, tiles across, tiles deep, light)}."""
    imgs = {}
    for name, v in F.items():
        if name.startswith('_'): continue
        if only and name not in only: continue
        for k in range(4):
            sh = not name.startswith('sign_')                                  # 0.92.0: a sign hangs over the shop door: no shadow on a floor under it
            t = v.turned(k); info = {}; im = t.render(shadow=sh, info=info); imgs[f'{name}_{k}'] = (im, t.tw, t.th, light_of(name, info, im))
            for j, fv in enumerate(FR.get(name, [])[1:]):
                ft = fv.turned(k); imgs[f'{name}_{k}_f{j + 1}'] = (ft.render(shadow=sh), ft.tw, ft.th, {})
    return imgs


BAND_END = 2700          # this generator's keys live above this row of the atlas; the stations helper's band starts here


def write(imgs):
    path = P('assets/buildings/fixtures.png'); meta_path = P('data/fixtures_atlas.json')
    old = load_json('data/fixtures_atlas.json'); old_im = Image.open(path).convert('RGBA')
    names = sorted(imgs, key=lambda n: (-imgs[n][0].height, n)); W = old_im.width; x = y = rowh = 0; meta = {}
    for n in names:
        im = imgs[n][0]
        if x + im.width > W: x = 0; y += rowh; rowh = 0
        meta[n] = dict(x=x, y=y, w=im.width, h=im.height, tw=imgs[n][1], th=imgs[n][2]); meta[n].update(imgs[n][3]); x += im.width; rowh = max(rowh, im.height)
    used = y + rowh
    assert used <= BAND_END, 'fixtures no longer fit above the stations band: %d rows' % used
    foreign = {k: m for k, m in old.items() if k not in meta}
    for k, m in list(foreign.items()):
        if int(m['y']) < BAND_END: print('dropping', k, '(a key of this atlas no longer drawn)'); del foreign[k]
    H = max([used] + [int(m['y']) + int(m['h']) for m in foreign.values()])
    out = Image.new('RGBA', (W, max(H, old_im.height if foreign else used)), (0, 0, 0, 0))
    if foreign: out.paste(old_im.crop((0, BAND_END, W, old_im.height)), (0, BAND_END))
    for n in names: out.paste(imgs[n][0], (meta[n]['x'], meta[n]['y']))
    if not foreign: out = out.crop((0, 0, W, used))
    out.save(path)
    new = dict(old)
    for k in [k for k in new if k not in foreign]: del new[k]
    new.update(meta)
    json.dump(new, open(meta_path, 'w'))
    print(len(F), 'fixtures,', len(meta), 'views,', out.size)


def sheet_of(imgs, path, sc=4):
    names = sorted({re.sub(r'_\d$', '', n) for n in imgs if not re.search(r'_f\d+$', n)}, key=lambda n: (n.split('@')[0], n))
    items = []
    for n in names:
        for k in range(4): items.append(('%s %s' % (n, 'FLBR'[k]) if k == 0 else 'FLBR'[k], imgs['%s_%d' % (n, k)][0]))
    look(items, path, scale=sc, cols=8); print(path)


def frames_of(only, path, sc=4):
    items = []
    for n in only:
        for k in (0, 1):
            items.append(('%s %s' % (n, 'FL'[k]), F[n].turned(k).render()))
            for j, f in enumerate(FR.get(n, [])[1:]): items.append(('f%d' % (j + 1), f.turned(k).render()))
    look(items, path, scale=sc, cols=max(len(FR.get(n, [1])) for n in only)); print(path)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'frames':
        frames_of(sys.argv[2:], os.path.join(PREVIEW, 'cityin_frames.png')); sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == 'sheet':
        sheet_of(pack(sys.argv[2:] or None), os.path.join(PREVIEW, 'cityin_fixtures.png')); sys.exit()
    write(pack())
