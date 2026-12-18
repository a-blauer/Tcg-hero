"""Shop fixtures, each built as a small solid model and drawn from all four sides.
Run:  python3 gen_fixtures.py            (writes assets/buildings/fixtures.png + data/fixtures_atlas.json)
      python3 gen_fixtures.py sheet a b  (also writes /tmp/fx_sheet.png for the named fixtures, or all)
Atlas keys are '<fixture>_<turn>' with turn 0 facing the viewer, 1 facing left, 2 facing away, 3 facing right.
"""
import sys, json, random, re
import numpy as np
from PIL import Image, ImageDraw
from vox import Vox, C
from forge import shade, rgb

WOOD, DARKW, IRON, BRASS, PAPER, GLASS = '#a8824e', '#6a4a30', '#6a6a76', '#e8b230', '#f6f0e0', '#9ad4f0'
PALE, STEEL, RED, FELT, SLATE = '#c8a468', '#86a4b8', '#c0392b', '#3f8a5a', '#3a3a46'
CARDS = ('#e8b230', '#5a8ae8', '#9a5ae0', '#6ac86a', '#e85a6a')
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
    for x in (7, 56): v.cyl(x + .5, 13.5, 1.1, 0, 9, BRASS); v.cyl(x + .5, 13.5, 2, 0, 1, BRASS)
    v.rod((7.5, 13.5, 7.5), (32, 13.5, 4.5), .8, RED); v.rod((32, 13.5, 4.5), (56.5, 13.5, 7.5), .8, RED)


@fixture('tavern', 4, 2, 30)
def _(v):
    v.box(1, 2, 0, 63, 30, 1, '#7a2a3a'); v.box(3, 4, 0, 61, 28, 1, '#963a48')
    for x0 in (6, 36):
        table(v, x0, 10, x0 + 22, 22, 10, WOOD); v.box(x0 + 2, 12, 10, x0 + 20, 20, 11, FELT)
        card_flat(v, x0 + 4, 13, 11, CARDS[0]); card_flat(v, x0 + 10, 14, 11, CARDS[1], 'x'); card_flat(v, x0 + 15, 13, 11, CARDS[3])
        for sx in (x0 + 6, x0 + 16):
            stool(v, sx, 26); stool(v, sx, 6)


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


@fixture('farm', 3, 2, 44, 4)
def _(v, ph=0):
    for k, (y0, top) in enumerate(((4, 24), (12, 15), (20, 6))):
        table(v, 2, y0, 46, y0 + 9, top, DARKW, thick=2)
        v.box(4, y0 + 1, top, 44, y0 + 8, top + 2, '#8a6a44'); v.box(5, y0 + 2, top + 1, 43, y0 + 7, top + 2, '#4a3426')
        for i in range(5):
            cx = 9 + i * 7.5 + (k % 2) * 1.5; g = ('#3a8a4a', '#4aa85a', '#2f7a44')[(i + k) % 3]
            v.cyl(cx, y0 + 4.5, .7, top + 2, top + 4, '#2f6a3a'); v.ell(cx, y0 + 4.5, top + 5.5, 2.8, 2.4, 2.6, g)
            if (i + k) % 2 == 0: v.box(cx + 1, y0 + 5, top + 6, cx + 2, y0 + 6, top + 7, '#e84a5a'); v.box(cx - 2, y0 + 5, top + 4, cx - 1, y0 + 6, top + 5, '#e84a5a')
        v.speck(k + 3 + ph * 7, ['#6ac86a'], 4, y0, top + 3, 44, y0 + 9, top + 9, .16)      # leaves stirring


@fixture('card_press@2', 3, 2, 56, 4)
def _(v, ph=0):
    d = UD[ph] * 3                                                                 # the platen comes down on the sheet and lifts again
    table(v, 4, 6, 44, 26, 14, WOOD, skirt=True); cards_on_front(v, 9, 3, 5, 6)
    v.box(13, 9, 14, 35, 23, 16, '#4a4a56'); v.box(16, 12, 16, 32, 20, 17, PAPER)
    for x in (9, 36): v.box(x, 13, 14, x + 3, 19, 38, SLATE)
    v.box(7, 12, 36, 41, 20, 40, SLATE); v.box(15, 11, 24 - d, 33, 21, 27 - d, IRON)
    v.cyl(24, 16, 1.6, 27 - d, 44, BRASS); v.box(14, 15, 44, 34, 17, 46, BRASS); v.ell(14, 16, 45, 1.8, 1.8, 1.8, BRASS); v.ell(34, 16, 45, 1.8, 1.8, 1.8, BRASS)
    v.paint('b', 8, 9, ['s' * 32], {'s': shade(rgb(WOOD), -1)})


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
    v.cyl(8.5, 8, 2.2, 12, 13, BRASS); v.cyl(8.5, 8, .8, 13, 20, BRASS); v.box(4, 6, 20, 13, 10, 22, '#2f7a4a'); v.box(5, 7, 19, 12, 9, 20, '#f6dc8a', glow=True)
    v.cyl(22, 8, 1.6, 12, 13, IRON); v.rod((22, 8, 13), (24, 8, 19), .7, IRON); v.ell(26, 8, 21.5, 3.6, 1.2, 3.6, IRON); v.ell(26, 8, 21.5, 2.5, 1.3, 2.5, GLASS)
    v.box(34, 5, 12, 42, 11, 18, '#bcdcf0', seam=('z', 2)); v.paint('t', 36, 6, ['pppp', 'pccp', 'pccp', 'pppp'], {'p': PAPER, 'c': '#9a5ae0'})


@fixture('paper_mill@2', 3, 2, 44, 4)
def _(v, ph=0):
    v.cyl(15, 16, 11.5, 0, 13, WOOD); v.cyl(15, 16, 11.9, 3, 4, IRON); v.cyl(15, 16, 11.9, 9, 10, IRON); v.cyl(15, 16, 10, 12, 13, '#f0ece0')
    v.speck(2 + ph, ['#dcd6c6'], 4, 6, 12, 26, 27, 13, .2)                         # the pulp stirs
    for x in (30, 43):                                                           # the drying horse: two rails, sheets over both
        for y in (11, 20): v.box(x, y, 0, x + 2, y + 2, 26, DARKW)
        v.box(x, 11, 12, x + 2, 22, 14, DARKW)
    for y in (11, 20): v.box(30, y, 24, 45, y + 2, 26, DARKW)
    for x0, drop in ((33, 9), (38, 12)):
        v.box(x0, 10, 26, x0 + 4, 23, 27, PAPER); v.box(x0, 22, 26 - drop, x0 + 4, 23, 27, PAPER); v.box(x0, 10, 26 - drop + 2, x0 + 4, 11, 27, PAPER)


@fixture('card_cutter@2', 2, 1, 28, 4)
def _(v, ph=0):
    d = UD[ph] * 3                                                                 # the blade swings down on its hinge
    for (x, y) in ((2, 2), (28, 2), (2, 12), (28, 12)): v.box(x, y, 0, x + 2, y + 2, 10, DARKW)   # a table
    v.box(1, 1, 10, 31, 15, 12, WOOD)
    v.box(4, 3, 12, 22, 13, 13, '#3f7a5a')                                       # the green cutting board
    v.box(4, 12, 13, 22, 13, 14, '#c8ccd4')                                      # a steel rule along its back edge
    v.box(9, 5, 13, 18, 11, 14, PAPER)                                           # a printed sheet under the knife
    v.rod((22, 12, 13), (7, 4, 23 - d), .8, IRON); v.box(5, 3, 22 - d, 9, 5, 25 - d, DARKW)  # the blade on its hinge, raised, and its grip
    v.box(24, 4, 12, 29, 11, 16, PAPER); v.box(24, 4, 16, 29, 11, 17, '#3b5c8a') # cut cards, stacked, backs up


# ------------------------------------------------------------------ the production line: every model of every station is its own machine
PINE, ROPE, STONE, MARBLE, INKY = '#c8a468', '#b9a06a', '#9a968c', '#e4e0d8', '#2a2a3a'
CAST, STEELD, BRIGHT, GREEN, NAVY, PULP = '#4e4c58', '#5c6270', '#aab2c0', '#2f5a48', '#2a3450', '#f0ece0'


def xcyl(v, x0, x1, cy, cz, r, col):
    """A cylinder lying along x: rollers, axles, wheels seen edge on from the front."""
    X, Y, Z = v._grid(); v._set(((Y - cy) ** 2 + (Z - cz) ** 2 <= r * r) & (X >= x0) & (X < x1), col)


def ycyl(v, y0, y1, cx, cz, r, col):
    """A cylinder lying along y: its round end faces the viewer."""
    X, Y, Z = v._grid(); v._set(((X - cx) ** 2 + (Z - cz) ** 2 <= r * r) & (Y >= y0) & (Y < y1), col)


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


@fixture('paper_mill', 3, 2, 30, 4)
def _(v, ph=0):
    """REFERENCE: a cooper's wash tub, low and wide, bound with two hoops of rope; the hand mold lying across it; one sheet pegged on a line between two posts. Working: the pulp stirs, the sheet stirs on the line."""
    v.cyl(14, 17, 10, 0, 8, PINE); v.cyl(14, 17, 10.4, 2, 3, ROPE); v.cyl(14, 17, 10.4, 5, 6, ROPE); v.cyl(14, 17, 8.6, 7, 8, PULP); v.speck(2 + ph, ['#dcd6c6'], 4, 8, 7, 24, 26, 8, .2)
    v.box(8, 13, 8, 20, 21, 9, DARKW); v.box(9, 14, 8, 19, 20, 9, '#d9c79a')                      # the mould, wire side up
    for x in (32, 44): v.box(x, 15, 0, x + 2, 17, 22, DARKW)
    o = (0, 1, 0, -1)[ph]
    v.rod((33, 16, 21), (45, 16, 21), .7, ROPE); v.box(36, 15, 16, 42, 17, 21, PAPER); v.box(36 + o, 15, 11, 42 + o, 17, 16, PAPER)


@fixture('paper_mill@3', 3, 2, 44, 4)
def _(v, ph=0):
    """REFERENCE: a stamping mill. Rags are beaten in a stone trough by three upright timber stampers shod with iron, lifted in turn by cams on a shaft; a timber frame guides them. The vat stands beside it. Working: the stampers rise and fall one after another."""
    v.cyl(11, 18, 9, 0, 13, WOOD); v.cyl(11, 18, 9.4, 3, 4, IRON); v.cyl(11, 18, 9.4, 9, 10, IRON); v.cyl(11, 18, 7.6, 12, 13, PULP); v.speck(2, ['#dcd6c6'], 3, 10, 12, 19, 26, 13, .2)
    v.box(23, 10, 0, 47, 24, 8, STONE); v.cut(25, 12, 5, 45, 22, 8); v.box(25, 12, 4, 45, 22, 5, '#d8d2c0')      # the trough, rag mash in the bottom of it
    for x in (23, 45): v.box(x, 15, 8, x + 2, 19, 40, DARKW)
    v.box(23, 15, 37, 47, 19, 40, DARKW); v.box(23, 16, 22, 47, 18, 24, DARKW)                  # head beam and guide rail
    for i, x in enumerate((28, 33, 38)):
        z0 = 5 + (0, 3, 6, 3)[(ph + i) % 4]
        v.box(x, 16, z0, x + 3, 19, z0 + 24, WOOD); v.box(x, 16, z0, x + 3, 19, z0 + 3, IRON); v.box(x + 1, 13, z0 + 11, x + 2, 16, z0 + 14, IRON)   # stamper, its iron shoe, the cam that lifts it
    v.rod((22, 14, 18), (47, 14, 18), 1.4, DARKW)


@fixture('paper_mill@4', 3, 2, 34, 4)
def _(v, ph=0):
    """REFERENCE: a Hollander beater. An oval iron tub with a wall down its middle, so the pulp runs round like a racetrack; over the near channel a hooded roll beats it, driven by a big spoked wheel on the roll's axle. Working: the wheel turns and the pulp runs."""
    v.cyl(24, 15, 21, 0, 12, CAST, ry=12); v.cyl(24, 15, 21, 11, 12, BRASS, ry=12); v.cyl(24, 15, 19.4, 11, 12, PULP, ry=10.4); v.speck(3 + ph, ['#dcd6c6'], 4, 4, 11, 44, 27, 12, .2)
    v.cyl(24, 15, 21.3, 3, 4, '#3a3844', ry=12.3)
    v.box(11, 14, 12, 37, 16, 14, CAST)                                                       # the midfeather
    ycyl(v, 16, 26, 24, 12, 7, '#5a5866'); v.cut(16, 16, 0, 32, 26, 11); v.cyl(24, 15, 21, 0, 11, CAST, ry=12)        # the hood over the roll (what dipped below the rim is put back as tub)
    v.cyl(24, 15, 21.3, 3, 4, '#3a3844', ry=12.3)
    ycyl(v, 19, 22, 24, 12, 7.3, BRASS)
    ycyl(v, 26, 29, 24, 12, 1.3, BRIGHT); wheel(v, 29, 31, 24, 12, 9, '#3a3844', turn=ph * np.pi / 8, col='#6a6876')


@fixture('paper_mill@5', 3, 2, 40, 3)
def _(v, ph=0):
    """REFERENCE: a Fourdrinier machine. A head box pours pulp on to an endless wire belt carried on a long frame; the wet web passes between a pair of press rolls and winds on to a reel at the far end. Steel, with brass fittings. Working: the wire and the web run."""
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
    a = ph * 2.1; v.box(43 + np.cos(a) * 3.4 - .5, 10, 12 + np.sin(a) * 3.4 - .5, 43 + np.cos(a) * 3.4 + .5, 24, 12 + np.sin(a) * 3.4 + .5, '#d8cdb0')   # the tail of the sheet on the reel, going round


@fixture('ink_vat', 2, 1, 26, 4)
def _(v, ph=0):
    """REFERENCE: an apothecary's mortar: a heavy stone bowl, narrower at the foot, the pestle standing in it; set on a low stool, jars of ground color beside it. Working: the pestle goes round the bowl."""
    table(v, 8, 3, 24, 14, 8, PINE); v.cyl(16, 8.5, 5.6, 8, 14, STONE, taper=-.3); v.cyl(16, 8.5, 4.2, 13, 14, INKY)
    dx, dy = ((1.6, 0), (0, 1.2), (-1.6, 0), (0, -1.2))[ph]
    v.rod((16 + dx, 8.5 + dy, 13), (19.5 + dx * .4, 7 + dy * .4, 21), 1.0, '#c4beb0'); pots(v)


@fixture('ink_vat@2', 2, 1, 26, 4)
def _(v, ph=0):
    """REFERENCE: a colorman's grinding slab: a thick slab of marble on a sturdy table, a pool of ink ground out on it, and the muller (a squat glass cone with a flat foot and a knob to hold) standing on the slab. Jars along the side. Working: the muller goes round on the pool."""
    table(v, 2, 2, 30, 15, 10, WOOD); v.box(4, 4, 10, 23, 13, 12, MARBLE); v.speck(5, ['#c8c4bc'], 4, 4, 11, 23, 13, 12, .15)
    v.box(7, 6, 12, 18, 11, 13, INKY); v.box(9, 5, 12, 16, 12, 13, INKY)
    cx, cy = ((17, 8.5), (14, 9.8), (11, 8.5), (14, 7.2))[ph]
    v.cyl(cx, cy, 2.8, 12, 14, '#bfe0ea'); v.cyl(cx, cy, 1.5, 14, 18, '#bfe0ea'); v.ell(cx, cy, 18.5, 2, 2, 1.6, '#d8f0f6')
    for y, c in ((5, '#2a4a8a'), (9, '#a83a6a'), (13, '#c8a020')): v.cyl(27, y, 1.6, 10, 14, c); v.cyl(27, y, 1, 14, 15, '#d8d0c0')


@fixture('ink_vat@3', 2, 1, 30, 4)
def _(v, ph=0):
    """REFERENCE: a hand quern: two round millstones on a stout timber stand, the lower bound with an iron band, the upper turned by an upright handle set near its rim, a dark eye at the center where the color is fed in. Working: the handle goes round with the upper stone."""
    v.box(6, 2, 0, 26, 15, 8, DARKW, seam=('x', 5)); v.box(5, 1, 7, 27, 16, 9, WOOD)
    v.cyl(16, 8.5, 7, 9, 13, '#8e8a80'); v.cyl(16, 8.5, 7.3, 10, 11, IRON); v.cyl(16, 8.5, 6.3, 13, 17, '#aaa69a'); v.speck(4 + ph, ['#96928a'], 9, 2, 13, 23, 15, 17, .2)
    a = ph * np.pi / 2; hx, hy = 16 + np.cos(a) * 4.5, 8.5 + np.sin(a) * 4.5
    v.cyl(16, 8.5, 1.6, 16, 17, INKY); v.cyl(hx, hy, .9, 17, 23, DARKW); v.ell(hx, hy, 23.5, 1.5, 1.5, 1.3, DARKW); pots(v, 12)


@fixture('ink_vat@4', 2, 1, 32, 4)
def _(v, ph=0):
    """REFERENCE: a two-roll ink mill: two cast-iron side frames, a pair of steel rolls side by side between them, a hopper over the nip, a tray beneath to catch the ink, a crank wheel on one end. Working: the crank goes round and ink runs down the rolls."""
    for x in (4, 23): v.box(x, 3, 0, x + 3, 14, 19, CAST)
    v.box(7, 3, 2, 23, 14, 4, '#6a6a76'); v.box(8, 4, 4, 22, 13, 5, INKY)
    xcyl(v, 7, 23, 6, 13, 2.9, BRIGHT); xcyl(v, 7, 23, 11.5, 13, 2.9, BRIGHT)
    for k in range(3): x = 9 + ((k * 5 + ph * 2) % 13); v.box(x, 4, 14, x + 1, 14, 17, INKY)             # streaks of ink carried round on the rolls
    xcyl(v, 7, 23, 6, 13, 2.2, BRIGHT); xcyl(v, 7, 23, 11.5, 13, 2.2, BRIGHT)
    v.box(7, 7, 16, 23, 11, 18, CAST); v.box(10, 6, 18, 20, 12, 24, '#6a6a76'); v.box(10, 6, 22, 20, 12, 23, BRASS); v.box(11, 7, 24, 19, 11, 25, INKY)
    a = ph * np.pi / 2; hy, hz = 8.5 + np.cos(a) * 4.2, 13 + np.sin(a) * 4.2
    xcyl(v, 26, 27, 8.5, 13, 1.2, BRIGHT); xcyl(v, 27, 29, 8.5, 13, 6, '#3a3844'); xcyl(v, 29, 30, 8.5, 13, 1.6, BRASS); v.rod((29, hy, hz), (31, hy, hz), .9, DARKW)


@fixture('ink_vat@5', 2, 1, 36, 4)
def _(v, ph=0):
    """REFERENCE: a triple roll mill: three polished rolls in a row in a heavy steel frame, a brass apron scraping the finished ink into a pan at the front, hand wheels on top to set the gap, and a flywheel on the end. Working: the flywheel turns and ink runs across the rolls."""
    v.box(2, 2, 0, 25, 15, 4, STEELD)
    for x in (2, 22): v.box(x, 2, 4, x + 3, 15, 21, '#7c8494'); v.cyl(x + 1.5, 8.5, .8, 21, 24, BRIGHT); v.cyl(x + 1.5, 8.5, 2.2, 24, 25, BRASS)
    for y in (4.5, 8.5, 12.5): xcyl(v, 5, 22, y, 16, 2.3, BRIGHT)
    for k in range(3): x = 6 + ((k * 6 + ph * 2) % 15); v.box(x, 3, 17, x + 1, 14, 19, INKY)             # ink carried over the rolls
    for y in (4.5, 8.5, 12.5): xcyl(v, 5, 22, y, 16, 1.7, BRIGHT)
    v.box(5, 13, 9, 22, 15, 11, BRASS); v.box(5, 12, 4, 22, 16, 7, '#6a6a76'); v.box(6, 13, 7, 21, 15, 8, INKY)
    xcyl(v, 25, 27, 8.5, 15, 1.2, BRIGHT); xcyl(v, 27, 30, 8.5, 15, 8, '#3a3844'); xcyl(v, 27, 30, 8.5, 15, 6, STEELD); xcyl(v, 30, 31, 8.5, 15, 2, BRASS)
    a = ph * np.pi / 2; xcyl(v, 27, 31, 8.5 + np.cos(a) * 6.2, 15 + np.sin(a) * 6.2, 1.3, BRASS)          # a brass weight on the rim shows it turning


@fixture('card_press', 3, 2, 30, 4)
def _(v, ph=0):
    """REFERENCE: a galley proof press: a flat iron bed on a wooden bench, the type and a sheet lying on it, and a heavy iron cylinder that is rolled over them by hand along two rails. Working: the cylinder rolls down the bed and back."""
    table(v, 4, 6, 44, 26, 12, PINE, skirt=True); cards_on_front(v, 9, 3, 5, 6)
    v.box(8, 9, 12, 40, 23, 14, '#4a4a56'); v.box(12, 11, 14, 26, 21, 15, PAPER)
    for y in (9, 22): v.box(8, y, 14, 40, y + 1, 15, IRON)
    cx = (33, 27, 21, 27)[ph]
    ycyl(v, 9, 23, cx, 18.5, 3.5, '#3a3844'); ycyl(v, 7, 9, cx, 18.5, 1.1, BRASS); ycyl(v, 23, 25, cx, 18.5, 1.1, BRASS)
    v.paint('b', 8, 9, ['s' * 32], {'s': shade(rgb(PINE), -1)})


@fixture('card_press@3', 3, 2, 46, 4)
def _(v, ph=0):
    """REFERENCE: a jobbing platen press of the Gordon kind, seen from its flywheel side: a compact cast-iron body on a wide foot, the bed upright and the platen standing open before it like a clam shell, a round ink disc above the bed, a feed board with its pile of sheets at waist height, a treadle at the foot, and the big spoked flywheel on the near side. Dark green enamel with brass. Working: the flywheel turns and the platen closes on the bed and opens."""
    DG = '#254838'; d = UD[ph]
    v.box(8, 8, 0, 40, 24, 3, DG); v.box(14, 10, 3, 30, 22, 24, GREEN, seam=('x', 8)); v.box(22, 13, 24, 28, 19, 37, GREEN)
    v.box(28, 10, 20, 31, 22, 38, GREEN)                                                                       # the bed, upright
    v.box(30, 12, 15, 36, 20, 18, DG); v.box(34 - d, 10, 16, 37 - d, 22, 33, '#3a6a56'); v.paint('l', 2, 31, ['pppppppp'] * 10, {'p': PAPER}, lim=(33 - d, 36 - d))   # the platen, a sheet on it
    v.cyl(26, 16, 6.6, 38, 40, BRIGHT); v.cyl(26, 16, 5.2, 39, 40, '#1a161f')                                   # the ink disc
    v.box(40, 13, 0, 43, 19, 20, GREEN); v.box(38, 9, 20, 47, 23, 22, WOOD); v.box(40, 11, 22, 46, 21, 25, PAPER)
    v.box(30, 24, 0, 40, 29, 2 - (d > 0), IRON)
    ycyl(v, 22, 25, 20, 14, 1.4, BRIGHT); wheel(v, 25, 27, 20, 14, 11, DG, turn=ph * np.pi / 8, col='#3a7a5e')


@fixture('card_press@4', 3, 2, 46, 4)
def _(v, ph=0):
    """REFERENCE: a flatbed cylinder press of the Wharfedale kind: a long low iron frame, a flat bed under a great impression cylinder set across the middle between two cheeks, a feed board sloping up behind the cylinder with sheets on it, and a spoked flywheel on the near side. Blue-black enamel with brass. Working: the flywheel turns and the bed runs under the cylinder and back."""
    d = UD[ph] * 3
    v.box(3, 7, 0, 45, 25, 14, NAVY, seam=('x', 14)); v.box(5, 9, 14, 43, 23, 16, '#4a4a56'); v.box(7 + d, 11, 16, 19 + d, 21, 17, PAPER)
    for y in (6, 24): v.box(23, y, 14, 31, y + 2, 29, NAVY)
    ycyl(v, 8, 24, 27, 22, 6, BRIGHT); ycyl(v, 13, 15, 27, 22, 6.3, BRASS)
    for y in (9, 21): v.box(42, y, 16, 44, y + 2, 35, NAVY)
    for i in range(7):
        v.box(30 + i * 2, 9, 28 + i, 32 + i * 2, 23, 30 + i, WOOD)
        if i >= 2: v.box(30 + i * 2, 11, 30 + i, 32 + i * 2, 21, 31 + i, PAPER)
    v.paint('f', 34, 10, ['bbbbbbbb', 'bbbbbbbb'], {'b': BRASS})
    ycyl(v, 25, 27, 11, 11, 1.3, BRIGHT); wheel(v, 27, 29, 11, 11, 9, '#1c2438', turn=ph * np.pi / 8, col='#4a5a8a')


@fixture('card_press@5', 3, 2, 54, 4)
def _(v, ph=0):
    """REFERENCE: a web rotary press: a tall open steel frame holding three cylinders stacked and geared together; a reel of paper at one end feeds a web through them and out on to a delivery table; a big brass gear on the near side, oil cups on top. Working: the gear turns and the web runs through."""
    v.box(2, 7, 0, 46, 25, 6, STEELD, seam=('x', 11))
    for x in (15, 31):
        for y in (8, 22): v.box(x, y, 6, x + 3, y + 3, 42, '#7c8494')
    for y in (8, 22): v.box(15, y, 39, 34, y + 3, 42, '#7c8494')
    for x in (16.5, 32.5): v.cyl(x, 16.5, 1.4, 42, 45, BRASS)
    v.box(15, 15, 40, 34, 18, 42, '#7c8494')
    for cz, c in ((13, '#6a6a76'), (23, '#c8a040'), (33, BRIGHT)): ycyl(v, 9, 25, 24.5, cz, 5, c)
    for y in (10, 20): v.box(6, y, 6, 8, y + 2, 13, STEELD)                                                # the reel on its stand
    ycyl(v, 9, 23, 7, 13, 1, BRIGHT); ycyl(v, 11, 21, 7, 13, 5, PAPER)
    v.box(7, 11, 17, 21, 21, 18, PAPER, seam=('x', 4, ph), dark=.92); v.box(28, 11, 27, 40, 21, 28, PAPER, seam=('x', 4, ph), dark=.92)   # the web in, and the printed web out
    v.box(36, 9, 6, 45, 23, 26, STEELD); v.box(37, 11, 26, 44, 21, 29, PAPER)
    for i, c in enumerate(CARDS[:3]): v.paint('t', 38 + i * 2, 13, ['c', 'c', 'c', 'c', 'c', 'c'], {'c': c}, lim=(28, 30))
    ycyl(v, 25, 27, 24.5, 23, 7, BRASS); ycyl(v, 25, 27, 24.5, 23, 4.5, '#b88a20'); wheel(v, 25, 27, 24.5, 23, 7, BRASS, hub=BRIGHT, turn=ph * np.pi / 8, col='#7a5a10')


@fixture('card_cutter', 2, 1, 22, 4)
def _(v, ph=0):
    """REFERENCE: the plainest way to cut a card: a table, a wooden board, a steel rule laid across the printed sheet and a knife to draw along it. Working: the knife is drawn along the rule."""
    d = UD[ph]
    table(v, 1, 1, 31, 15, 12, PINE); v.box(4, 3, 12, 22, 13, 13, '#b08a58'); v.box(7, 5, 13, 19, 11, 14, PAPER)
    v.box(13, 3, 14, 15, 13, 15, '#c8ccd4'); v.box(17, 5 + d, 14, 18, 9 + d, 15, '#c8ccd4'); v.box(17, 9 + d, 14, 18, 12 + d, 15, DARKW)      # the rule, and the knife beside it
    v.box(24, 4, 12, 29, 11, 15, PAPER); v.box(24, 4, 15, 29, 11, 16, '#3b5c8a')


@fixture('card_cutter@3', 2, 1, 36, 4)
def _(v, ph=0):
    """REFERENCE: a lever guillotine: two iron side frames joined by a head beam, a wide blade that comes straight down between them on to the pile, and a long hand lever with a red grip rising from the right-hand frame. Working: the lever is pulled and the blade comes down."""
    d = (0, 1, 3, 1)[ph]
    v.box(2, 2, 0, 30, 15, 10, CAST, seam=('x', 7)); v.box(1, 1, 10, 31, 16, 12, '#6a6a76')
    for x in (4, 24): v.box(x, 6, 12, x + 2, 10, 28, IRON)
    v.box(4, 6, 26, 26, 10, 29, IRON); v.box(6, 7, 18 - d, 24, 9, 23 - d, '#c8ccd4'); v.box(6, 7, 18 - d, 24, 9, 19 - d, '#f0f2f6')
    v.box(9, 4, 12, 21, 14, 15, PAPER)
    v.rod((25, 8, 27), (30.5, 8, 33 - d * 2), .9, IRON); v.ell(30.5, 8, 33.5 - d * 2, 1.7, 1.7, 1.7, RED)


@fixture('card_cutter@4', 2, 1, 40, 4)
def _(v, ph=0):
    """REFERENCE: a heavy iron guillotine: a closed cast arch over the table, a clamp bar screwed down on the pile by a brass hand wheel on top, a broad blade behind it, a brass maker's plate on the head. Black iron. Working: the hand wheel turns and the blade comes down."""
    BL = '#33313c'; d = UD[ph]
    v.box(1, 1, 0, 31, 15, 11, BL, seam=('x', 10)); v.box(0, 0, 11, 32, 16, 13, '#5a5866')
    for x in (3, 25): v.box(x, 5, 13, x + 4, 11, 32, BL)
    v.box(3, 5, 29, 29, 11, 33, BL); v.paint('f', 11, 31, ['bbbbbbbbbb'], {'b': BRASS})
    v.box(7, 7, 17 - d, 25, 9, 23 - d, '#c8ccd4'); v.box(7, 7, 17 - d, 25, 9, 18 - d, '#f0f2f6')
    v.box(8, 9, 15, 24, 11, 17, '#5a5866'); v.cyl(16, 8, 1, 33, 36, BRIGHT); v.cyl(16, 8, 4.5, 36, 37, BRASS)
    a = ph * np.pi / 2; v.box(16 + np.cos(a) * 3.2 - .6, 8 + np.sin(a) * 3.2 - .6, 37, 16 + np.cos(a) * 3.2 + .6, 8 + np.sin(a) * 3.2 + .6, 39, '#7a5a10')       # the wheel's grip, going round
    v.box(10, 3, 13, 22, 14, 15, PAPER)


@fixture('card_cutter@5', 2, 1, 42, 4)
def _(v, ph=0):
    """REFERENCE: a die-cutting press: a steel bed carrying the printed sheet, a head that slides on four bright columns and drives the die (a block set with steel rules in the shape of cards) straight down, a brass hand wheel above, and a tray at the side where the cut cards pile up. Working: the die comes down on the sheet and lifts."""
    d = UD[ph] * 3
    v.box(1, 1, 0, 31, 15, 10, STEELD, seam=('x', 10)); v.box(2, 2, 10, 24, 14, 12, '#9aa2b0'); v.box(5, 4, 12, 21, 12, 13, PAPER)
    for i, c in enumerate(CARDS[:3]): v.paint('t', 6 + i * 5, 5, ['cccc'] * 6, {'c': c}, lim=(12, 13))
    for (x, y) in ((4, 4), (22, 4), (4, 12), (22, 12)): v.cyl(x, y, 1, 12, 30, BRIGHT)
    v.box(2, 2, 28, 24, 14, 33, STEELD); v.box(5, 4, 20 - d, 21, 12, 24 - d, '#5a5866'); v.cyl(13, 8, 2, 24 - d, 28, BRIGHT)
    v.cyl(13, 8, 1, 33, 37, BRIGHT); v.cyl(13, 8, 5, 37, 38, BRASS); v.paint('f', 9, 31, ['bbbbbbbb'], {'b': BRASS})
    a = ph * np.pi / 2; v.box(13 + np.cos(a) * 3.6 - .6, 8 + np.sin(a) * 3.6 - .6, 38, 13 + np.cos(a) * 3.6 + .6, 8 + np.sin(a) * 3.6 + .6, 40, '#7a5a10')
    v.box(25, 3, 10, 31, 13, 12, WOOD); v.box(26, 4, 12, 30, 11, 16, PAPER); v.box(26, 4, 16, 30, 11, 17, '#3b5c8a')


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


@fixture('kitchen', 3, 1, 44, 4)
def _(v, ph=0):
    v.box(3, 3, 0, 29, 13, 15, '#3a3a44'); v.box(2, 2, 15, 30, 14, 17, '#50505c')
    v.paint('f', 8, 10, ['kkkkkkkkkkkkkkkk'] + ['kooyooykkoyookyk'] + ['koyyoyoyyoyyoyok'] + ['kkkkkkkkkkkkkkkk'], {'k': '#1e1e24'}); v.paint('f', 9, 9, [('ooyooy..oyoo.y', 'yoo.oyoy.ooyoo', 'oyoyo.ooyoy.oy', '.oyooyo.oyooyo')[ph], ('oyyoyoyyoyyoyo', 'yoyyoyyoyoyyoy')[ph % 2]], {'o': '#ff7a2a', 'y': '#ffd04a'}, glow=True)      # the fire flickers
    v.paint('f', 5, 13, ['b' * 22], {'b': '#6a6a76'}); v.paint('b', 4, 12, ['b' * 24], {'b': '#50505c'})
    v.cyl(11, 8, 4.2, 17, 22, IRON); v.cyl(11, 8, 3.4, 21, 22, '#d8a050'); v.box(6, 7, 19, 7, 9, 21, IRON); v.box(15, 7, 19, 16, 9, 21, IRON)
    v.cyl(24, 6, 2.2, 17, 36, SLATE); v.cyl(24, 6, 3, 36, 38, SLATE)
    table(v, 33, 4, 46, 12, 10, PALE)
    v.ell(37.5, 8, 11.5, 3, 2.2, 2, '#d8a050'); v.ell(43, 8, 11.3, 1.6, 1.6, 1.6, '#e84a4a')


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


@fixture('alchemist', 3, 1, 36, 4)
def _(v, ph=0):
    table(v, 2, 3, 46, 13, 12, DARKW); v.box(4, 5, 4, 44, 11, 5, DARKW)
    for i, (cx, c) in enumerate(((9, '#e84a5a'), (19, '#5ac86a'), (29, '#9a5ae0'), (39, '#5a8ae8'))):
        v.ell(cx, 8, 15, 3.2, 3.2, 3.2, c); v.cyl(cx, 8, 1.1, 17, 21, GLASS); v.paint('f', cx - 2, 16, ['w'], {'w': '#ffffff'})
        v.paint('f', cx - 1 + (ph + i) % 3, 14 + (ph * 2 + i) % 4, ['w'], {'w': '#ffffff'})      # bubbles rising
    v.rod((9, 8, 21), (19, 8, 21), .7, GLASS); v.rod((29, 8, 21), (39, 8, 21), .7, GLASS)
    for cx, c in ((8, '#e8b230'), (14, '#d8d0c0'), (24, '#5ac86a'), (34, '#e84a5a'), (40, '#d8d0c0')): v.cyl(cx, 8, 1.8, 5, 9, c)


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


@fixture('sleeve_cutter', 3, 1, 36, 4)
def _(v, ph=0):
    d = UD[ph] * 3                                                                 # the blade arm comes down
    table(v, 2, 3, 46, 13, 11, PALE)
    v.box(5, 4, 11, 23, 12, 12, '#4a6a52'); v.paint('t', 6, 5, ['w.........w.....w', '.................', '.................', '.................', '.................', 'w.........w.....w'], {'w': '#cfe8d4'})      # the cutting board, ruled
    v.box(5, 11, 12, 23, 12, 13, IRON); v.rod((5.5, 11.5, 13), (20 + d * .3, 11.5, 22 - d), .9, IRON); v.ell(21 + d * .3, 11.5, 22.6 - d, 1.8, 1.6, 1.8, RED)      # the blade arm, raised
    v.box(8, 5, 12, 16, 10, 13, '#d8f0ff')                                              # a sheet under the blade
    v.box(27, 5, 11, 34, 11, 16, '#bfe4f8', seam=('z', 2)); v.paint('t', 28, 6, ['wwwww'], {'w': '#ffffff'})      # cut sleeves, stacked
    for z, c in ((11, CARDS[1]), (13, CARDS[4]), (15, CARDS[0])): v.box(37, 5, z, 44, 10, z + 2, c); v.box(37, 5, z + 1, 44, 10, z + 2, '#f6f0e0') if z == 15 else None      # boxed, ready for the rack
    v.paint('t', 38, 6, ['ccccc', 'ccccc'], {'c': CARDS[0]})


@fixture('binder_bench', 3, 1, 36, 4)
def _(v, ph=0):
    d = (0, .7, 0, -.7)[ph]                                                        # the glue brush is stirred
    table(v, 2, 3, 46, 13, 11, WOOD)
    v.box(5, 5, 11, 12, 11, 12, '#7a4a2e'); v.box(13, 5, 11, 20, 11, 12, '#7a4a2e'); v.box(12, 5, 11, 13, 11, 13, IRON)        # an open binder, rings up the middle
    v.box(6, 6, 12, 12, 10, 13, PAPER); v.box(13, 6, 12, 19, 10, 13, PAPER)
    v.paint('t', 7, 7, ['c.c', '...', 'c.c'], {'c': CARDS[1]}); v.paint('t', 15, 7, ['c.c', '...', 'c.c'], {'c': CARDS[3]})
    v.cyl(25, 8, 2.2, 11, 15, '#b8603a'); v.cyl(25, 8, 1.4, 14, 15, '#f0e8c8'); v.rod((25 + d, 8, 15), (27 + d * 1.5, 6.5, 20), .6, DARKW)        # the glue pot and its brush
    for i, c in enumerate(('#7a4a2e', '#2f5a8a', '#8a2a3a', '#3f6a48')):                # finished binders, standing in a row
        v.box(31 + i * 3.5, 5, 11, 34 + i * 3.5, 11, 21, c)
        for f in 'fb': v.paint(f, (31 + int(i * 3.5) + 1) if f == 'f' else (48 - 34 - int(i * 3.5) + 1), 17, ['g'], {'g': BRASS})


@fixture('mat_loom', 3, 2, 50, 4)
def _(v, ph=0):
    d = UD[ph]                                                                     # the reed beats the cloth down
    for x in (4, 41): v.box(x, 8, 0, x + 3, 24, 3, DARKW); v.box(x, 10, 3, x + 3, 13, 36, DARKW); v.box(x, 19, 3, x + 3, 22, 20, DARKW)      # the frame: tall posts at the back, short ones in front
    v.box(4, 10, 34, 44, 13, 37, DARKW); v.box(4, 19, 18, 44, 22, 20, DARKW)                # top beam and breast beam
    mat = ('#3a6a9a', '#4a86c0', '#e8b230')
    for i in range(16):                                                                    # the cloth, running down from the top beam to the breast beam
        y = 13 + i * 6 // 16; z = 33 - i
        v.box(8, y, z, 40, y + 1, z + 1, mat[0] if i % 5 else mat[2])
    for x in range(9, 40, 4): v.box(x, 13, 30, x + 1, 14, 34, '#f6f0e0')                  # warp threads still bare at the top
    v.box(6, 15, 24 - d, 42, 16, 25 - d, PALE)                                            # the reed bar across the cloth
    for x in (10, 36): v.box(x, 15, 25 - d, x + 1, 16, 34, PALE)
    sx = (11, 19, 27, 35)[ph]; v.box(sx, 16, 21, sx + 4, 17, 22, '#e8b230')                 # the shuttle, thrown across
    v.box(10, 25, 0, 38, 29, 1, mat[1]); v.box(10, 25, 1, 38, 29, 4, mat[0]); v.box(10, 28, 1, 38, 29, 4, mat[2])      # a finished mat, rolled, on the floor in front
    v.box(9, 24, 1, 10, 30, 4, shade(rgb(mat[0]), -1)); v.box(38, 24, 1, 39, 30, 4, shade(rgb(mat[0]), -1))


@fixture('pack_sealer', 3, 1, 40, 4)
def _(v, ph=0):
    d = UD[ph] * 3                                                                 # the lever is pulled down on the bar
    body = '#8a8a96'
    v.box(3, 3, 0, 31, 13, 14, body); v.box(3, 3, 0, 31, 13, 2, SLATE); v.box(2, 2, 14, 32, 14, 16, SLATE)
    v.box(6, 5, 16, 16, 11, 22, body); v.box(7, 6, 21, 15, 10, 22, PAPER); v.paint('t', 9, 7, ['ccc', 'ccc'], {'c': CARDS[1]})      # the hopper, with cards in
    v.box(19, 5, 16, 29, 11, 18, '#c0392b'); v.box(19, 5, 18, 29, 11, 19, '#e8e8f0')      # the heated bar
    v.rod((24, 8, 19), (24, 5 + d * .4, 27 - d), .8, IRON); v.ell(24, 4.6 + d * .4, 27.6 - d, 1.8, 1.8, 1.8, '#2a2a32')      # and its lever
    v.paint('f', 7, 10, ['kkkkkkkkkkkkkkkkkkkk', 'kllllllllllllllllllk', 'kkkkkkkkkkkkkkkkkkkk'], {'k': '#3a3a46', 'l': '#b4b4c0'}); v.paint('f', 26, 6, ['gg', 'gg'], {'g': '#6ac86a' if ph < 2 else '#e8b230'}, glow=True)
    for face in 'lr': v.paint(face, 3, 11, ['kkkkkk', '......', 'kkkkkk', '......', 'kkkkkk'], {'k': '#5a5a66'})
    v.paint('b', 20, 11, ['kkkkkkkkkk', 'k........k', 'k........k', 'kkkkkkkkkk'], {'k': '#5a5a66'})
    v.box(34, 4, 0, 46, 12, 7, '#b89058'); v.cut(35, 5, 3, 45, 11, 7)                    # a crate of finished packs
    for i in range(3):
        for j in range(2): booster(v, 35 + i * 3.4, 5 + j * 3, 3, PACKS[(i + j * 2) % 5])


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


@fixture('restoration_table', 3, 1, 40, 4)
def _(v, ph=0):
    d = UD[ph] * 2                                                                 # the brush is drawn along
    table(v, 2, 3, 46, 13, 12, PALE)
    v.box(5, 4, 12, 23, 12, 13, '#e8e4d8')                                              # a clean white mat
    v.box(9, 6, 13, 15, 11, 14, PAPER); v.paint('t', 10, 7, ['cccc', 'c..c', 'cccc'], {'c': CARDS[2]})      # the card being worked on, under a lens on an arm
    v.cyl(20, 5.5, 1.6, 13, 14, IRON); v.rod((20, 5.5, 14), (18, 6.5, 22), .7, IRON); v.rod((18, 6.5, 22), (13, 8, 20), .7, IRON)
    v.ell(12, 8.3, 19.6, 3.4, 3.2, 1.0, IRON); v.ell(12, 8.3, 19.9, 2.5, 2.3, .9, GLASS)
    for i, c in enumerate(('#e84a5a', '#5a8ae8', '#ffd04a', '#f6f0e0')): v.cyl(27 + i * 3.6, 6, 1.4, 12, 15, c); v.cyl(27 + i * 3.6, 6, .8, 15, 16, '#3a3a46')      # pots of colour
    v.rod((28 - d, 10.5, 12.8), (36 - d, 10.5, 12.8), .6, DARKW); v.box(36 - d, 10, 12, 38 - d, 11, 13, '#f6f0e0')      # a fine brush
    v.box(40, 5, 12, 45, 11, 16, '#bcdcf0', seam=('z', 2))                               # restored cards, sleeved and stacked
    v.box(5, 4, 4, 43, 12, 5, shade(rgb(PALE), -1)); v.box(8, 5, 5, 18, 11, 8, '#b89058'); v.box(24, 5, 5, 34, 11, 7, '#d8d0c0')      # a shelf underneath: a box of worn cards, blotting paper


@fixture('mail_desk', 3, 1, 44, 4)
def _(v, ph=0):
    d = UD[ph] * 2
    table(v, 2, 4, 46, 13, 11, WOOD, skirt=True)
    v.box(3, 3, 11, 45, 6, 30, DARKW)                                                   # pigeonholes along the back of the desk
    for r in range(3):
        for c in range(6):
            x0 = 5 + c * 6.6; z0 = 13 + r * 5.5
            v.box(x0, 5, z0, x0 + 5, 6, z0 + 4, shade(rgb(DARKW), -2))
            if (r * 3 + c * 5) % 4 != 0: v.box(x0 + 1, 5, z0, x0 + 4, 6, z0 + 1 + (r + c) % 3, ('#f6f0e0', '#e8d8a8', '#d8e8f0')[(r + c) % 3])
    v.paint('b', 4, 28, ['s' * 40] + ['.' * 40] * 8 + ['s' * 40] + ['.' * 40] * 7 + ['s' * 40], {'s': shade(rgb(DARKW), -1)})
    v.box(7, 7, 11, 19, 12, 16, '#b89058'); v.paint('t', 8, 9, ['tttttttttt'], {'t': '#e8d8a8'}); v.paint('f', 10, 14, ['rrrr', 'rrrr'], {'r': RED})      # a parcel, taped and stamped
    v.box(22, 8, 11, 30, 12, 12, PAPER); v.box(23, 8, 12, 29, 12, 13, '#e8d8a8')
    v.rod((24 + d, 10, 13), (26 + d, 9, 19), .5, '#f6f0e0')                                             # a quill, writing                                        # letters
    v.cyl(36, 9, 2.2, 11, 13, '#8a2a2a'); v.cyl(36, 9, 1, 13, 17, DARKW); v.ell(36, 9, 17.5, 1.6, 1.6, 1.4, DARKW)      # the stamp and its pad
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


# ------------------------------------------------------------------ stations off the line: plain, sturdy, master's
OFFLINE = ['lumber_camp', 'quarry', 'farm', 'sleeve_cutter', 'binder_bench', 'mat_loom', 'kitchen', 'workshop', 'alchemist', 'pack_sealer', 'restoration_table', 'mail_desk',
           'market_stall', 'goods_rack', 'appraisal_desk', 'auction_block', 'cellar_hatch',
           'bargain_bin', 'singles_binder', 'trade_counter', 'deck_table', 'snack_bar', 'preorder_desk', 'vending_machine']


def better(v, lvl):
    """The same station, better made. Sturdy: seasoned oak, shod and edged with iron. Master's: dark walnut, shod and edged with brass."""
    o = Vox.__new__(Vox); o.tw, o.th, o.W, o.D, o.H = v.tw, v.th, v.W, v.D, v.H; o.col = v.col.copy(); o.on = v.on.copy(); o.glow = v.glow.copy()
    c = o.col.astype(int); r, g, b = c[..., 0], c[..., 1], c[..., 2]
    wood = o.on & (r > g) & (g > b) & (r - b > 40) & (r - b < 135) & (r < 215)
    k = np.array((.86, .78, .70) if lvl == 2 else (.66, .48, .42)); o.col[wood] = np.clip(c[wood] * k, 0, 255).astype(np.uint8)
    metal = np.array(C(IRON if lvl == 2 else BRASS), np.uint8)
    Z = np.arange(o.H)[None, None, :] + np.zeros(o.on.shape, int)
    up = np.zeros_like(o.on); up[:, :, :-1] = o.on[:, :, 1:]
    gap = np.zeros_like(o.on)
    for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)):
        n = np.roll(o.on, sh, axis=ax)
        if ax == 0: n[0 if sh == 1 else -1, :, :] = False
        else: n[:, 0 if sh == 1 else -1, :] = False
        gap |= ~n
    grey = o.on & (np.abs(r - g) < 14) & (b - r > -6) & (b - r < 34) & (r > 50) & (r < 150)       # cast and sheet metal: the body of a machine
    if lvl == 3: o.col[grey] = np.clip(c[grey] * np.array((.60, .68, .98)), 0, 255).astype(np.uint8)   # a master's machine is enamelled deep blue
    else: o.col[grey] = np.clip(c[grey] * np.array((.88, .90, .98)), 0, 255).astype(np.uint8)
    body = wood | grey
    o.col[wood & (Z < 2)] = metal                                       # shod feet
    o.col[wood & ~up & gap & (Z >= 6)] = metal                          # a metal edge round every top
    o.col[grey & ~up & gap & (Z >= 6)] = np.array(C('#aab2c0' if lvl == 2 else BRASS), np.uint8)
    return o


for _n in OFFLINE:
    for _l in (2, 3):
        F['%s@%d' % (_n, _l)] = better(F[_n], _l)
        if _n in FR: FR['%s@%d' % (_n, _l)] = [F['%s@%d' % (_n, _l)]] + [better(f, _l) for f in FR[_n][1:]]


# ------------------------------------------------------------------ pack and write
def pack(only=None):
    imgs = {}
    for name, v in F.items():
        if only and name not in only: continue
        for k in range(4):
            t = v.turned(k); imgs[f'{name}_{k}'] = (t.render(), t.tw, t.th)
            for j, fv in enumerate(FR.get(name, [])[1:]):                  # the other frames of a machine that moves: '<name>_<turn>_f<frame>'
                ft = fv.turned(k); imgs[f'{name}_{k}_f{j + 1}'] = (ft.render(), ft.tw, ft.th)
    return imgs


def sheet(imgs, path='/tmp/fx_sheet.png', sc=4, cols=8):
    names = sorted({n.rsplit('_', 1)[0] for n in imgs if not re.search(r'_f\d$', n)}, key=lambda n: (n.split('@')[0], n))
    cw = max(im.width for im, _, _ in imgs.values()) * sc + 8; ch = max(im.height for im, _, _ in imgs.values()) * sc + 18
    per = cols // 4
    out = Image.new('RGBA', (cw * 4 * per, ch * ((len(names) + per - 1) // per)), (150, 118, 84, 255)); d = ImageDraw.Draw(out)
    for i, n in enumerate(names):
        for k in range(4):
            im = imgs[f'{n}_{k}'][0]; big = im.resize((im.width * sc, im.height * sc), Image.NEAREST)
            x = ((i % per) * 4 + k) * cw; y = (i // per) * ch
            out.alpha_composite(big, (x + 4, y + ch - big.height - 2)); d.text((x + 3, y + 2), f'{n} {"FLBR"[k]}' if k == 0 else "FLBR"[k], fill=(255, 255, 255))
    out.save(path); print(path, out.size)


def frames_sheet(only, path='/tmp/fx_frames.png', sc=4):
    """For looking over what moves: each named machine's frames side by side, from the front and from the left."""
    names = [n for n in (only or sorted(FR)) if n in FR]; tiles = []
    for n in names:
        for k in (0, 1): tiles.append((n, k, [f.turned(k).render() for f in FR[n]]))
    cw = max(im.width for _, _, fs in tiles for im in fs) * sc + 6; ch = max(im.height for _, _, fs in tiles for im in fs) * sc + 16
    nf = max(len(fs) for _, _, fs in tiles); per = 2
    out = Image.new('RGBA', (cw * nf * per, ch * ((len(tiles) + per - 1) // per)), (150, 118, 84, 255)); d = ImageDraw.Draw(out)
    for i, (n, k, fs) in enumerate(tiles):
        for j, im in enumerate(fs):
            big = im.resize((im.width * sc, im.height * sc), Image.NEAREST); x = ((i % per) * nf + j) * cw; y = (i // per) * ch
            out.alpha_composite(big, (x + 3, y + ch - big.height - 2))
            if j == 0: d.text((x + 3, y + 2), f'{n} {"FL"[k]}', fill=(255, 255, 255))
    out.save(path); print(path, out.size)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'frames':
        frames_sheet(sys.argv[2:] or None); sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == 'sheet':
        sheet(pack(sys.argv[2:] or None)); sys.exit()
    imgs = pack(); names = sorted(imgs, key=lambda n: -imgs[n][0].height); W = 2048; x = y = rowh = 0; meta = {}
    for n in names:
        im, tw, th = imgs[n]
        if x + im.width > W: x = 0; y += rowh; rowh = 0
        meta[n] = dict(x=x, y=y, w=im.width, h=im.height, tw=tw, th=th); x += im.width; rowh = max(rowh, im.height)
    atlas = Image.new('RGBA', (W, y + rowh), (0, 0, 0, 0))
    for n in names: atlas.paste(imgs[n][0], (meta[n]['x'], meta[n]['y']))
    atlas.save('../assets/buildings/fixtures.png'); json.dump(meta, open('../data/fixtures_atlas.json', 'w'))
    print(len(F), 'fixtures,', len(names), 'views,', atlas.size)
