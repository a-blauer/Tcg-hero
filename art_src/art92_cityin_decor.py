"""0.92.0 (cityin): the shop's decorations (rugs, wall pieces, furniture, plants, lights and showpieces, in nine sets), redrawn with
the art guide's renderer (art92_cityin_vox.py): palette ramps, light from the top left, selective outlines and soft contact shadows. The
models are the 0.90.0 pieces carried over, with the Wingback Chair and both candelabras built again, and every piece that gives off
light carrying its light in its atlas entry ("light": kind, "lx", "ly": where in the picture the light sits). Writes
assets/buildings/decor.png and data/decor_atlas.json (keys '<piece>_<turn>' as before; wall pieces one view and a 'pad', rugs two).
Run from art_src:   python3 art92_cityin_decor.py            python3 art92_cityin_decor.py sheet [a b]   (a 3x sheet in PREVIEW)
"""
import sys, os, json, random, math
import numpy as np
from PIL import Image, ImageDraw
from art92_cityin_vox import Vox, C, shade, rgb, mid, HEX, M, look, PAL, RAMPS, report, report_line, P, PREVIEW, load_json

HEX.update({
    '#a8824e': ('wood', 3), '#6a4a30': ('wood_dark', 2), '#6a6a76': ('iron', 3), '#e8b230': ('brass', 4), '#f6f0e0': ('ui_paper', 4),
    '#9ad4f0': ('ice', 3), '#c8a468': ('wood_light', 2), '#86a4b8': ('steel', 3), '#c0392b': ('cloth_red', 2), '#3f8a5a': ('cloth_green', 2),
    '#3a3a46': ('slate', 2), '#b07a46': ('wood', 3), '#5a3a26': ('wood_dark', 2), '#c89a5e': ('wood_light', 2), '#3a8a4a': ('leaf', 3),
    '#4aa85a': ('leaf', 4), '#2a6a3a': ('leaf_dark', 3), '#a8a4a0': ('stone', 4), '#8a8690': ('stone', 3), '#f0c040': ('gold', 4),
    '#c8901c': ('gold', 2), '#c87a3a': ('copper', 2), '#8a1e34': ('cloth_red', 1), '#b8304a': ('cloth_red', 2), '#2a3a6a': ('cloth_navy', 2),
    '#5a8ae8': ('cloth_blue', 3), '#f4ecd0': ('cloth_white', 4), '#ffcf5a': ('fire', 4), '#f4ecd8': ('ui_paper', 3), '#7a3a4a': ('cloth_red', 1),
    '#b8603a': ('clay', 3), '#4a3426': ('wood_dark', 1), '#2a1c18': ('wood_dark', 0), '#e85a6a': ('berry', 3), '#6ac86a': ('rarity_uncommon', 2),
    '#9a5ae0': ('rarity_epic', 2), '#fff4c0': ('fire', 5), '#ffa030': ('fire', 3), '#fff0a0': ('fire', 5), '#5a4a3a': ('bark_dark', 2),
})
WOOD, DARKW, IRON, BRASS, PAPER, GLASS = '#a8824e', '#6a4a30', '#6a6a76', '#e8b230', '#f6f0e0', '#9ad4f0'
PALE, STEEL, RED, FELT, SLATE = '#c8a468', '#86a4b8', '#c0392b', '#3f8a5a', '#3a3a46'
OAK, WALNUT, PINE = '#b07a46', '#5a3a26', '#c89a5e'
LEAF, LEAF2, LEAF3 = '#3a8a4a', '#4aa85a', '#2a6a3a'
STONE, STONE2 = '#a8a4a0', '#8a8690'
GOLD, GOLD2 = '#f0c040', '#c8901c'
COPPER = '#c87a3a'
VELVET, VELVET2 = '#8a1e34', '#b8304a'
NAVY, SKY = '#2a3a6a', '#5a8ae8'
CANDLE, FLAME = '#f4ecd0', '#ffcf5a'
CARDS = (('rarity_mythic', 2), ('rarity_rare', 2), ('rarity_epic', 2), ('rarity_uncommon', 2), ('berry', 3))
CARDBACK = '#7a3a4a'
CREAM = '#f4ecd8'
D = {}          # name -> (model, spot)


def piece(name, tw, th, h=40, spot='floor'):
    def deco(fn):
        v = Vox(tw, th, h); fn(v); D[name] = (v, spot); return fn
    return deco


def dk(c, k=1): return shade(rgb(c), -k)
def lt(c, k=1): return shade(rgb(c), k)


# ------------------------------------------------------------------ small parts
def pot(v, cx, cy, r=4.2, h=7, col='#b8603a', soil='#4a3426'):
    v.cyl(cx, cy, r, 0, h, col, taper=-.28); v.cyl(cx, cy, r + .6, h - 2, h, col); v.cyl(cx, cy, r - .9, h - 1, h, soil)


def legs4(v, x0, y0, x1, y1, z, col, w=2):
    for lx in (x0, x1 - w):
        for ly in (y0, y1 - w): v.box(lx, ly, 0, lx + w, ly + w, z, col)


def slab(v, x0, y0, x1, y1, z0, z1, col, **k): v.box(x0, y0, z0, x1, y1, z1, col, **k)


def flame(v, cx, cy, z, big=False):
    v.ell(cx, cy, z + 1, 1.0 if not big else 1.6, 1.0 if not big else 1.6, 1.4 if not big else 2.2, FLAME, glow=True)
    v.box(int(cx), int(cy), z + (2 if not big else 3), int(cx) + 1, int(cy) + 1, z + (3 if not big else 5), '#fff4c0', glow=True)


def candle(v, cx, cy, z, h=4):
    """A white candle and its flame: a small clean teardrop, orange at the foot, white-gold in the middle, yellow at the tip (0.92.0)."""
    v.cyl(cx, cy, 1.4, z, z + h, ('cloth_white', 4)); x, y = int(cx), int(cy)
    v.box(x, y, z + h, x + 1, y + 1, z + h + 1, ('bark_dark', 2))
    v.box(x, y, z + h + 1, x + 1, y + 1, z + h + 2, ('fire', 3), glow=True); v.box(x, y, z + h + 2, x + 1, y + 1, z + h + 3, ('fire', 5), glow=True)
    v.box(x, y, z + h + 3, x + 1, y + 1, z + h + 4, ('fire', 4), glow=True)


def leafball(v, cx, cy, cz, r, col=LEAF, seed=1, bloom=None, rz=None):
    """A ball of leaves: one round mass and three smaller lobes round its top, each lit as a ball, so it reads as clusters of leaves and
    not as noise (0.92.0: the older pieces scattered single pixels of a darker and a lighter green); blossom in small clumps."""
    r_ = random.Random(seed); rz = rz or r * .9
    v.ell(cx, cy, cz, r, min(r, 6.4), rz, col)
    for k in range(3):
        a = k * 2.1 + r_.random() * .6; v.ell(cx + math.cos(a) * r * .55, cy + math.sin(a) * min(r, 6.4) * .4, cz + rz * .45, r * .5, min(r, 6.4) * .5, rz * .45, lt(col))
    if bloom:
        for k in range(4):
            a = k * 1.6 + r_.random(); bx, bz = int(cx + math.cos(a) * r * .6), int(cz + rz * .3 + math.sin(a) * rz * .3)
            v.box(bx, int(cy) + int(min(r, 6.4) * .6), bz, bx + 2, int(cy) + int(min(r, 6.4) * .6) + 1, bz + 2, bloom)


def frame_rows(w, h, ch='g'):
    return [ch * w] + [ch + '.' * (w - 2) + ch] * (h - 2) + [ch * w]


def wall_board(v, x0, x1, z0, z1, col, depth=2, y0=0):
    """A flat thing hung on the wall: a board from x0 to x1 and z0 to z1, `depth` px out from the wall."""
    v.box(x0, y0, z0, x1, y0 + depth, z1, col)


def rug(v, x0, y0, x1, y1, field, border, pattern=None, round_=False, fringe=None):
    if round_:
        cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
        v.cyl(cx, cy, rx, 0, 1, border, ry=ry); v.cyl(cx, cy, rx - 1.6, 0, 1, field, ry=ry - 1.6)
    else:
        v.box(x0, y0, 0, x1, y1, 1, border); v.box(x0 + 2, y0 + 2, 0, x1 - 2, y1 - 2, 1, field)
    if fringe:
        for x in range(x0 + 1, x1 - 1, 2): v.box(x, y0 - 1, 0, x + 1, y0, 1, fringe); v.box(x, y1, 0, x + 1, y1 + 1, 1, fringe)
    if pattern: pattern(v)


# ================================================================== RUSTIC TAVERN
@piece('d_rag_rug', 2, 2, 4, 'rug')
def _(v):
    cols = ['#c0583a', '#e8c070', '#5a7ab0', '#e8dcc0', '#8a4a6a']
    for i, r in enumerate((14, 12, 10, 8, 6, 4, 2)): v.cyl(16, 16, r, 0, 1, cols[i % 5], ry=r * .82)


@piece('d_barrel_table', 1, 1, 30)
def _(v):
    v.cyl(8, 8, 5.4, 0, 14, OAK); v.cyl(8, 8, 6.0, 3, 5, IRON); v.cyl(8, 8, 6.0, 10, 12, IRON); v.cyl(8, 8, 5.0, 13, 14, dk(OAK))
    v.box(4, 6, 14, 7, 9, 18, '#a86a2a'); v.box(4, 6, 17, 7, 9, 18, '#f8f0d8')                     # a mug of ale
    v.cyl(11, 9, 1.6, 14, 15, '#e8dcc0'); candle(v, 11, 9, 15, 3)


def ycyl(v, cx, cz, r, y0, y1, col, glow=False):
    """A cylinder lying toward the viewer (0.92.0: the renderer's own, its end a flat face, its rim round)."""
    v.ycyl(y0, y1, cx, cz, r, col, glow)


@piece('d_kegs', 2, 1, 30)
def _(v):
    stave, end, hoop = '#a8703e', '#d0a060', '#4a4248'
    v.box(1, 3, 0, 31, 13, 2, WALNUT)
    for x, z in ((8, 7.5), (23, 7.5), (15.5, 18)):
        ycyl(v, x, z, 5.4, 2, 12, stave); ycyl(v, x, z, 4.8, 12, 13, end)
        for yy in (4, 9): ycyl(v, x, z, 5.7, yy, yy + 1, hoop)
        v.paint('f', int(x) - 1, int(z) + 1, ['bb', 'bb'], {'b': BRASS})
        v.paint('f', int(x) - 3, int(z) + 3, ['.dddd.'], {'d': dk(end)})


@piece('d_antlers', 2, 1, 40, 'wall')
def _(v):
    v.box(12, 0, 18, 20, 3, 26, WALNUT); v.box(13, 2, 19, 19, 4, 25, dk(WALNUT))
    bone = '#e8dcc0'
    for s in (-1, 1):
        cx = 16 + s * 2
        pts = [(cx, 3, 24), (cx + s * 5, 3, 28), (cx + s * 9, 3, 33)]
        v.rod(pts[0], pts[1], .9, bone); v.rod(pts[1], pts[2], .8, bone)
        v.rod(pts[1], (cx + s * 6, 3, 34), .7, bone); v.rod((cx + s * 8, 3, 31), (cx + s * 12, 3, 31), .7, bone)
        v.rod((cx + s * 3, 3, 26), (cx + s * 2, 3, 30), .7, bone)


@piece('d_hearth', 3, 1, 46)
def _(v):
    st = '#9a8a80'
    v.box(1, 1, 0, 47, 11, 30, st, seam=('z', 5)); v.box(0, 0, 28, 48, 12, 32, WALNUT)               # the stone breast and a wooden mantel
    for x in range(1, 47, 7):
        for z in range(0, 28, 5): v.paint('f', x + (3 if (z // 5) % 2 else 0), z + 4, ['s'], {'s': dk(st)})
    v.cut(13, 6, 2, 35, 11, 21); v.box(13, 5, 2, 35, 6, 21, '#2a1c18')                               # the firebox
    v.box(12, 6, 21, 36, 11, 23, dk(st)); v.box(10, 6, 0, 38, 13, 2, dk(st))                          # its lintel and the hearthstone
    for x in (17, 24, 30): v.rod((x - 2, 8, 3), (x + 3, 9, 4), 1.2, WALNUT)                           # logs
    for cx, h in ((19, 9), (24, 12), (29, 8)):
        v.ell(cx, 8, 4 + h / 2, 2.6, 1.6, h / 2, '#ff8a2a', glow=True); v.ell(cx, 8.5, 3 + h / 3, 1.5, 1.2, h / 3, '#ffe080', glow=True)
    v.box(8, 3, 32, 12, 7, 37, '#3a6a9a'); v.box(36, 3, 32, 39, 6, 38, '#c0583a')                     # a jug and a vase on the mantel
    candle(v, 23, 5, 32, 3); candle(v, 26, 5, 32, 4)


@piece('d_settle', 2, 1, 34)
def _(v):
    v.box(2, 4, 0, 30, 12, 8, OAK, seam=('x', 7)); v.box(1, 3, 8, 31, 13, 10, dk(OAK))
    v.box(2, 3, 10, 30, 5, 30, OAK, seam=('x', 5)); v.box(1, 2, 29, 31, 6, 31, WALNUT)
    for x in (1, 28): v.box(x, 3, 8, x + 3, 13, 16, WALNUT)
    v.box(5, 6, 10, 13, 12, 12, '#a83a2a'); v.box(18, 6, 10, 26, 12, 12, '#a83a2a')                   # two cushions


@piece('d_lantern_hook', 1, 1, 40, 'wall')
def _(v):
    v.box(7, 0, 30, 9, 4, 31, IRON); v.box(8, 3, 27, 9, 4, 30, IRON)
    v.box(5, 2, 17, 11, 7, 27, '#3a3a40'); v.box(6, 2, 18, 10, 7, 26, '#ffd070', glow=True)
    v.cut(6, 2, 18, 10, 2, 26); v.box(4, 1, 26, 12, 8, 28, '#3a3a40'); v.box(7, 3, 28, 9, 5, 29, '#3a3a40')
    v.paint('f', 7, 25, ['k', 'k', 'k', 'k', 'k', 'k', 'k'], {'k': '#3a3a40'})


@piece('d_shields', 2, 1, 40, 'wall')
def _(v):
    v.rod((6, 2, 14), (26, 2, 34), .9, WALNUT); v.rod((26, 2, 14), (6, 2, 34), .9, WALNUT)          # crossed spears behind
    for s, (body, rim) in ((-1, ('#2a5a9a', BRASS)), (1, ('#a83a2a', BRASS))):
        cx = 16 + s * 6
        v.cyl(cx, 3, 6.2, 0, 0, rim)
        X, Y, Z = v._grid(); m = (((X - cx) / 6.2) ** 2 + ((Z - 24) / 7.2) ** 2 <= 1) & (Y >= 1) & (Y < 4)
        v._set(m, rim); m2 = (((X - cx) / 5.0) ** 2 + ((Z - 24) / 6.0) ** 2 <= 1) & (Y >= 3) & (Y < 5); v._set(m2, body)
        v.ell(cx, 4.5, 24, 1.6, 1, 1.6, BRASS)


@piece('d_drying_herbs', 1, 1, 40, 'wall')
def _(v):
    v.box(2, 0, 32, 14, 3, 34, WALNUT)
    for i, (x, c) in enumerate(((4, '#e8a030'), (8, '#c06a8a'), (12, '#8ab060'))):
        v.box(x, 2, 29, x + 1, 3, 32, '#c8b080')
        v.ell(x + .5, 3, 25, 1.8, 1.4, 4.5, c); v.speck(5 + i, [dk(c), lt(c), LEAF], x - 2, 1, 19, x + 3, 6, 31, .5)


# ================================================================== FOREST GROVE
@piece('d_fern', 1, 1, 30)
def _(v):
    pot(v, 8, 8, 4.4, 7, '#9a6a4a')
    for a in range(8):
        ang = a * np.pi / 4 + .3; L = 6.5 + (a % 2) * 1.5
        v.rod((8, 8, 8), (8 + np.cos(ang) * L, 8 + np.sin(ang) * L * .8, 11 + (a % 3)), 1.0, LEAF if a % 2 else LEAF2)
    v.ell(8, 8, 11, 3.6, 3.2, 3.2, LEAF3); v.speck(3, [LEAF2, '#6ac86a'], 0, 0, 7, 16, 16, 16, .4)


@piece('d_moss_rug', 2, 2, 4, 'rug')
def _(v):
    v.cyl(16, 16, 14.5, 0, 1, ('leaf_dark', 3), ry=12); v.cyl(16, 16, 12.5, 0, 1, ('leaf', 3), ry=10.2)      # 0.92.0: a moss rug in soft rings, a few flowers
    v.cyl(16, 16, 8.5, 0, 1, ('leaf', 4), ry=6.8); v.cyl(16, 16, 4, 0, 1, ('leaf', 3), ry=3.2)
    for (x, y, c) in ((9, 11, ('petal_white', 3)), (22, 20, ('petal_yellow', 3)), (21, 9, ('petal_white', 3)), (10, 21, ('petal_yellow', 3))): v.box(x, y, 0, x + 2, y + 2, 1, c)


@piece('d_toadstool', 1, 1, 24)
def _(v):
    v.cyl(8, 8, 3.0, 0, 9, '#f0e4c8', taper=.15); v.ell(8, 8, 10, 6.8, 6.4, 3.6, '#d8402a'); v.cut(0, 0, 0, 16, 16, 9)
    v.cyl(8, 8, 3.0, 0, 9, '#f0e4c8', taper=.15); v.cyl(8, 8, 6.2, 9, 10, '#f0d8c0')
    for x, y in ((5, 6), (10, 5), (7, 9), (11, 9), (4, 9), (8, 4)): v.paint('t', x, y, ['ww', 'ww'], {'w': '#fff4e8'})


@piece('d_birdhouse', 1, 1, 42)
def _(v):
    v.box(5, 6, 0, 11, 11, 2, dk(WALNUT)); v.box(7, 7, 2, 9, 9, 24, WALNUT)
    v.box(4, 5, 24, 12, 11, 33, '#7aa0c8'); v.paint('f', 7, 30, ['.kk.', 'kkkk', '.kk.'], {'k': '#2a1c18'})
    for i in range(5): v.box(3 + i, 4, 33 + i, 13 - i, 12, 34 + i, '#c0583a')
    v.box(7, 11, 26, 9, 13, 27, WALNUT)
    v.ell(5, 9, 35, 1.6, 1.4, 1.4, '#e8c040'); v.box(3, 9, 35, 4, 10, 36, '#e87a30')                  # a little bird on the roof


@piece('d_ivy_trellis', 2, 1, 40, 'wall')
def _(v):
    for x in range(3, 30, 5): v.box(x, 0, 6, x + 1, 2, 36, PALE)
    for z in range(8, 36, 6): v.box(2, 1, z, 30, 2, z + 1, PALE)
    r = random.Random(4)
    for i in range(46):
        x = r.uniform(3, 29); z = r.uniform(7, 35 - abs(x - 16) * .35)
        v.ell(x, 2.5, z, 1.6, 1.0, 1.4, r.choice((LEAF, LEAF2, LEAF3)))
    for x, z, c in ((8, 20, '#f0a0c0'), (20, 28, '#ffffff'), (25, 14, '#f0a0c0'), (12, 31, '#ffe070')): v.paint('f', x, z, ['c'], {'c': c})
    v.box(4, 0, 0, 28, 6, 6, '#9a6a4a'); v.box(5, 1, 5, 27, 5, 6, '#4a3426')                          # its planter on the floor


@piece('d_hanging_basket', 1, 1, 40, 'wall')
def _(v):
    v.box(2, 0, 33, 14, 1, 35, IRON); v.box(12, 0, 30, 14, 5, 33, IRON); v.box(12, 4, 28, 14, 5, 31, IRON)     # a bracket out from the wall
    for x in (5, 8, 11): v.box(x, 4, 18, x + 1, 5, 29, '#c8b080') if False else v.rod((12.5, 4.5, 28), (x, 5, 19), .55, '#c8b080')
    v.cyl(8, 5, 4.4, 15, 19, '#b88a50', taper=-.3); v.cyl(8, 5, 3.6, 18, 19, '#4a3426')
    leafball(v, 8, 5, 20, 4.6, LEAF2, 9, '#ff8ab0', rz=2.4)
    for x, z in ((4, 12), (6, 10), (11, 11), (12, 14)): v.box(x, 6, z, x + 1, 7, 18, LEAF)
    for x, z in ((4, 12), (11, 11)): v.box(x, 6, z, x + 1, 7, z + 1, '#ff8ab0')


@piece('d_bonsai', 1, 1, 34)
def _(v):
    v.box(2, 4, 0, 14, 12, 2, WALNUT); for_ = [(3, 5), (12, 5), (3, 10), (12, 10)]
    for x, y in for_: v.box(x, y, 2, x + 1, y + 1, 10, WALNUT)
    v.box(2, 4, 10, 14, 12, 12, WALNUT)
    v.box(4, 5, 12, 12, 11, 15, '#3a5a7a'); v.box(5, 6, 14, 11, 10, 15, '#4a3426')
    v.rod((8, 8, 15), (6, 8, 19), 1.2, '#6a4a30'); v.rod((6, 8, 19), (10, 8, 23), 1.0, '#6a4a30'); v.rod((10, 8, 23), (11, 8, 25), .8, '#6a4a30')
    for cx, cz, r in ((4.5, 20, 2.6), (11, 24.5, 3.2), (7, 26, 2.4)): leafball(v, cx, 8, cz, r, '#3a7a40', int(cx * 3), rz=1.8)


@piece('d_stump_table', 1, 1, 22)
def _(v):
    v.cyl(8, 8, 5.6, 0, 11, '#7a5434', taper=.12); v.cyl(8, 8, 5.4, 11, 12, '#d8b080')
    v.paint('t', 5, 6, ['.rrrr.', 'r.  .r', 'r .. r', 'r.  .r', '.rrrr.'], {'r': '#b88a58'})
    v.speck(2, ['#5a3a20', '#9a7044'], 0, 0, 0, 16, 16, 11, .4)
    v.box(3, 4, 12, 7, 8, 13, '#e8dcc0'); v.box(4, 5, 13, 6, 7, 16, '#c8b090')                         # a cup and a little vase
    v.cyl(10.5, 9, 1.3, 12, 16, '#5a8ae8'); v.ell(10.5, 9, 17.5, 1.8, 1.8, 1.6, '#f0e060')


@piece('d_grove_tree', 2, 2, 72)
def _(v):
    v.cyl(16, 18, 10, 0, 6, '#8a7a6a'); v.cyl(16, 18, 10.8, 5, 7, '#9a8a7a'); v.cyl(16, 18, 9.2, 6, 7, '#4a3426')
    v.cyl(16, 18, 3.0, 6, 30, '#6a4a30'); v.rod((16, 18, 24), (9, 16, 36), 1.8, '#6a4a30'); v.rod((16, 18, 26), (24, 19, 38), 1.8, '#6a4a30')
    for i, (cx, cy, cz, r) in enumerate(((16, 17, 46, 11), (8, 16, 38, 7.5), (24, 19, 40, 8), (12, 20, 52, 7), (21, 15, 53, 7))):
        leafball(v, cx, cy, cz, r, LEAF if i % 2 else LEAF2, i + 11, '#f0e070' if i == 0 else None)
    for x, y in ((7, 23), (25, 13), (11, 12)): v.ell(x, y, 7.6, 1.3, 1.3, .8, '#e8a0c0')


@piece('d_flower_cart', 2, 1, 34)
def _(v):
    v.box(3, 4, 8, 29, 12, 16, OAK, seam=('x', 4)); v.box(2, 3, 15, 30, 13, 17, WALNUT)
    for x in (5, 27):
        v.rod((x, 8, 6), (x, 8, 7), 5.5, WALNUT); v.rod((x - .2, 8, 6), (x + .2, 8, 6), 4.2, OAK)
    v.rod((30, 8, 14), (31, 8, 4), 1, WALNUT)
    r = random.Random(3)
    for i in range(20):
        x = 5 + (i % 10) * 2.4; y = 6 + (i // 10) * 3
        v.ell(x, y, 19, 1.8, 1.8, 2.2, r.choice((LEAF, LEAF2)))
        v.box(int(x), int(y), 20, int(x) + 1, int(y) + 1, 22, r.choice(('#ff6a8a', '#ffe070', '#ffffff', '#c080f0', '#ff9a40')))


# ================================================================== SEASIDE
@piece('d_fish_net', 2, 1, 40, 'wall')
def _(v):
    rope = '#d8c090'
    for i in range(8):
        x = 3 + i * 3.7; top = 33 - abs(i - 3.5) * 1.2
        v.box(int(x), 1, 13 + abs(i - 3.5), int(x) + 1, 2, int(top), rope)
    for z in range(15, 33, 3): v.box(3, 1, z, 30, 2, z + 1, rope)
    v.box(1, 0, 33, 31, 3, 35, WALNUT)
    for x, z, c in ((8, 19, '#e84a3a'), (23, 25, '#ffffff'), (14, 29, '#e8c040'), (27, 17, '#e84a3a')): v.ell(x, 3, z, 1.8, 1.4, 1.8, c)
    v.paint('f', 17, 23, ['..s..', 'sssss', '.sss.', 's...s'], {'s': '#f08a70'})


@piece('d_rope_rug', 2, 2, 4, 'rug')
def _(v):
    for i, r in enumerate((14, 12.5, 11, 9.5, 8, 6.5, 5, 3.5, 2)): v.cyl(16, 16, r, 0, 1, '#d8c090' if i % 2 == 0 else '#b89a68', ry=r * .78)


@piece('d_anchor', 1, 1, 36)
def _(v):
    ir = '#4a525e'
    v.box(3, 6, 0, 13, 11, 2, '#8a7a6a')
    v.box(7, 8, 4, 9, 10, 28, ir); v.box(4, 8, 22, 12, 10, 24, ir); v.cyl(8, 9, 2.4, 28, 31, ir); v.cut(7, 8, 29, 9, 10, 30)
    for s in (-1, 1): v.rod((8, 9, 4), (8 + s * 6, 9, 9), 1.1, ir); v.rod((8 + s * 6, 9, 9), (8 + s * 6.5, 9, 12), 1.1, ir)
    v.rod((8, 9, 30), (13, 9, 26), .6, '#c8b080'); v.rod((13, 9, 26), (12, 10, 2), .6, '#c8b080')


@piece('d_ship_wheel', 2, 1, 40, 'wall')
def _(v):
    X, Y, Z = v._grid(); cx, cz = 16, 23
    ring = (np.abs(np.hypot(X - cx, Z - cz) - 8.6) < 1.4) & (Y >= 1) & (Y < 4); v._set(ring, OAK)
    for a in range(8):
        ang = a * np.pi / 4
        v.rod((cx, 2.5, cz), (cx + np.cos(ang) * 12, 2.5, cz + np.sin(ang) * 12), .9, OAK)
        v.ell(cx + np.cos(ang) * 12.5, 2.5, cz + np.sin(ang) * 12.5, 1.2, 1.2, 1.2, WALNUT)
    v.cyl(cx, 2.5, 2.6, 0, 0, BRASS); v.ell(cx, 3, cz, 2.6, 1.6, 2.6, BRASS)


@piece('d_lighthouse', 1, 1, 46)
def _(v):
    v.box(3, 4, 0, 13, 12, 3, '#8a7a6a')
    for z in range(3, 32, 2): v.cyl(8, 8, 4.0 - z * .06, z, z + 2, '#e84a3a' if (z // 6) % 2 == 0 else '#f4ecd8')
    v.cyl(8, 8, 3.2, 32, 34, SLATE); v.cyl(8, 8, 2.4, 34, 38, '#ffe080', glow=True); v.cyl(8, 8, 3.0, 38, 40, SLATE); v.cyl(8, 8, 1.4, 40, 42, SLATE)


@piece('d_aquarium', 2, 2, 56)
def _(v):
    v.cyl(16, 16, 12, 0, 10, WALNUT); v.cyl(16, 16, 12.6, 9, 11, BRASS)
    v.cyl(16, 16, 11.2, 11, 44, '#24589a'); v.cyl(16, 16, 10.4, 43, 44, '#5ab0d8')
    X, Y, Z = v._grid(); rim = (np.hypot(X - 16, Y - 16) > 10.4) & (np.hypot(X - 16, Y - 16) <= 12) & (Z >= 44) & (Z < 46); v._set(rim, BRASS)
    v.cyl(16, 16, 11.2, 11, 14, '#d8c890')
    for x, z, c in ((8, 34, '#ff8ac8'), (20, 39, '#8ae0ff'), (14, 24, '#c8a0ff'), (23, 28, '#ff8ac8')):
        v.paint('f', x - 2, z, ['.ccc.', 'ccccc', 'c.c.c', 'c.c.c', '.c..c'], {'c': c}, glow=True)
    for x, h, c in ((6, 8, '#3a9a5a'), (10, 5, '#ff7a6a'), (25, 10, '#3a9a5a'), (19, 4, '#f0c060')): v.paint('f', x, 13 + h, ['g'] * h, {'g': c})
    v.paint('f', 5, 40, ['w', 'w', '.', 'w'], {'w': '#c8f0ff'})


@piece('d_porthole', 1, 1, 40, 'wall')
def _(v):
    X, Y, Z = v._grid(); r = np.hypot(X - 8, Z - 24)
    v._set((r <= 6.6) & (Y >= 0) & (Y < 3), BRASS); v._set((r <= 4.8) & (Y >= 2) & (Y < 4), '#4a90c8')
    v.paint('f', 6, 27, ['ww.', 'w..'], {'w': '#c8f0ff'})
    for a in range(6): v.ell(8 + np.cos(a * np.pi / 3) * 5.7, 3, 24 + np.sin(a * np.pi / 3) * 5.7, .7, .7, .7, dk(BRASS))


@piece('d_coral_jar', 1, 1, 24)
def _(v):
    v.cyl(8, 8, 6.2, 0, 2, WALNUT); v.cyl(8, 8, 5.8, 2, 15, '#9ad4e4'); v.cyl(8, 8, 6.2, 14, 16, '#5a9ab0')
    v.cyl(8, 8, 5.4, 2, 5, '#e8d8a0')
    for x, z, c in ((4, 9, '#ff7a6a'), (8, 11, '#ff9ab0'), (11, 8, '#f0c060'), (6, 13, '#ff7a6a')):
        v.paint('f', x - 1, z, ['c.c', 'ccc', '.c.', '.c.'], {'c': c})
    v.paint('f', 3, 14, ['w', 'w', '.', 'w'], {'w': '#ffffff'})


@piece('d_deck_chair', 1, 1, 26)
def _(v):
    wd = '#d8b080'
    for x in (2, 13):
        v.rod((x, 13, 0), (x, 3, 20), .8, wd); v.rod((x, 3, 0), (x, 12, 9), .8, wd)
    for i in range(9):                                                                             # the canvas, striped down its length: a sling from the top of the back to the front of the seat
        y = 3.6 + i * 1.1; z = 19 - i * 1.6
        for x in range(3, 13): v.box(x, y, z, x + 1, y + 1.4, z + 1.6, '#e84a3a' if (x // 2) % 2 == 0 else '#f4ecd8')
    v.rod((2, 13, 7), (13, 13, 7), .7, wd)


@piece('d_sea_chart', 2, 1, 40, 'wall')
def _(v):
    wall_board(v, 3, 29, 14, 34, '#e8d8b0')
    v.paint('f', 4, 33, frame_rows(24, 19, 'k'), {'k': '#b89a68'})
    v.paint('f', 6, 31, ['....ggg.........ggg.....',
                         '...ggggg.......ggggg....',
                         '...gggg.........ggg.....',
                         '....gg....bbb......o....',
                         '.........bbbbb..........',
                         '.....x....bbb.......gg..',
                         '..................gggg..',
                         '..gg...............gg...',
                         '.gggg.....r.............',
                         '..gg....................',
                         '............ggg.........',
                         '...........gggg.........',
                         '............gg......x...'], {'g': '#8ab070', 'b': '#5a8ab8', 'x': '#c0392b', 'r': '#3a3a46', 'o': '#e8b230'})
    v.box(3, 0, 13, 29, 3, 14, WALNUT); v.box(3, 0, 34, 29, 3, 35, WALNUT)


@piece('d_shell_lamp', 1, 1, 34)
def _(v):
    v.cyl(8, 8, 3.4, 0, 3, '#e8d8c0'); v.ell(8, 8, 6, 3.6, 3.2, 3.4, '#f0c8b0'); v.cyl(8, 8, 1.0, 9, 20, BRASS)
    v.cyl(8, 8, 5.0, 20, 27, '#bfe4e8', glow=True, taper=.35); v.cyl(8, 8, 5.0, 20, 21, '#8ac0c8', glow=True)
    for x in (5, 8, 11): v.paint('f', x, 5, ['s'], {'s': '#e8a890'})


# ================================================================== ARCANE LIBRARY
def books(v, x0, x1, y0, y1, z0, z1, seed):
    r = random.Random(seed); x = x0
    while x < x1 - 1:
        w = r.choice((1, 2, 2)); h = r.randint(max(2, int((z1 - z0) * .6)), z1 - z0)
        v.box(x, y0, z0, min(x1, x + w), y1, z0 + h, r.choice(('#8a2a3a', '#2a4a8a', '#3a6a3a', '#6a3a8a', '#a8823a', '#5a3a26')))
        x += w + r.choice((0, 0, 1))


@piece('d_bookcase', 2, 1, 50)
def _(v):
    wd = WALNUT
    v.box(1, 2, 0, 31, 12, 44, wd); v.box(0, 1, 43, 32, 13, 46, dk(wd))
    for z0, z1 in ((3, 12), (14, 23), (25, 33), (35, 42)):
        v.cut(3, 4, z0, 29, 12, z1); books(v, 3, 29, 5, 11, z0, z1, z0)
    v.box(20, 6, 35, 26, 11, 37, '#e8dcc0'); v.ell(23, 8, 38.5, 1.6, 1.6, 1.6, '#c8a0e0', glow=True)       # a glass orb on the top shelf


@piece('d_globe', 1, 1, 34)
def _(v):
    v.cyl(8, 8, 4.2, 0, 2, WALNUT); for_ = None
    for a in range(3): v.rod((8, 8, 2), (8 + np.cos(a * 2.1) * 4, 8 + np.sin(a * 2.1) * 4, 0), .7, WALNUT)
    v.cyl(8, 8, 1.0, 2, 14, WALNUT)
    v.ell(8, 8, 21, 6, 6, 6, '#3a6aa8'); v.speck(14, ['#6aa05a', '#8ab870', '#e8d8a0'], 0, 0, 14, 16, 16, 28, .45)
    X, Y, Z = v._grid(); ring = (np.abs(np.hypot(X - 8, Z - 21) - 7.2) < .8) & (np.abs(Y - 8) < 1); v._set(ring, BRASS)


@piece('d_crystal_ball', 1, 1, 30)
def _(v):
    v.cyl(8, 8, 3.8, 0, 2, '#3a2a4a'); v.cyl(8, 8, 1.6, 2, 9, '#3a2a4a', taper=-.4)
    for a in range(3): v.rod((8, 8, 9), (8 + np.cos(a * 2.1) * 3.4, 8 + np.sin(a * 2.1) * 3.4, 12), .6, BRASS)
    v.ell(8, 8, 15, 4.8, 4.8, 4.8, '#b89af0', glow=True); v.ell(8, 8, 15, 2.8, 2.8, 2.8, '#e8d8ff', glow=True)
    v.paint('f', 6, 18, ['w.', '.w'], {'w': '#ffffff'})


@piece('d_star_rug', 3, 2, 4, 'rug')
def _(v):
    v.box(1, 3, 0, 47, 29, 1, '#e8c860'); v.box(2, 4, 0, 46, 28, 1, '#1e2a5a'); v.box(4, 6, 0, 44, 26, 1, '#2a3a78')
    r = random.Random(5)
    for i in range(26): v.paint('t', r.randint(5, 42), r.randint(7, 24), ['s'], {'s': r.choice(('#e8e0ff', '#ffe890', '#c8d8ff'))})
    v.paint('t', 20, 11, ['...y...', '...y...', 'yyyyyyy', '..yyy..', '.y...y.'], {'y': '#ffe070'})
    X, Y, Z = v._grid(); moon = (np.hypot(X - 33, Y - 18) < 4) & ~(np.hypot(X - 35, Y - 17) < 3.4) & (Z < 1); v._set(moon, '#f0e8c0')


@piece('d_candelabra', 1, 1, 40)
def _(v):
    """0.92.0: a brass candelabrum for a reading table: a round stepped foot, a turned stem with a knop, two arms curving up and out to
    their cups, three white candles, the middle one tallest."""
    g = ('brass', 4)
    v.cyl(8, 8, 4.0, 0, 1, ('brass', 3)); v.cyl(8, 8, 3.0, 1, 3, g); v.cyl(8, 8, 1.0, 3, 24, g); v.ell(8, 8, 11, 2.0, 2.0, 1.4, g); v.ell(8, 8, 18, 1.6, 1.6, 1.1, g)
    for sx in (-1, 1):
        v.rod((8, 8, 20), (8 + sx * 3, 8, 21), .55, g); v.rod((8 + sx * 3, 8, 21), (8 + sx * 5, 8, 23), .55, g); v.rod((8 + sx * 5, 8, 23), (8 + sx * 5, 8, 26), .55, g)
        v.cyl(8 + sx * 5 + .5, 8.5, 1.8, 26, 27, g); candle(v, 8 + sx * 5 + .5, 8.5, 27, 4)
    v.cyl(8.5, 8.5, 2.0, 24, 25, g); candle(v, 8.5, 8.5, 25, 7)


@piece('d_scroll_rack', 2, 1, 40, 'wall')
def _(v):
    v.box(2, 0, 10, 30, 5, 34, WALNUT)
    for z0 in (12, 18, 24, 30):
        v.cut(3, 2, z0, 29, 5, z0 + 4)
        for x in range(4, 28, 3): v.rod((x + 1, 2, z0 + 2), (x + 1, 5.5, z0 + 2), 1.3, '#e8dcc0' if (x + z0) % 4 else '#d8c8a0'); v.paint('f', x, z0 + 2, ['r'], {'r': '#b83a3a' if (x + z0) % 3 == 0 else '#c8b080'})


@piece('d_orrery', 1, 1, 42)
def _(v):
    v.cyl(8, 8, 4.4, 0, 3, WALNUT); v.cyl(8, 8, 1.0, 3, 18, BRASS); v.cyl(8, 8, 2.4, 17, 19, BRASS)
    v.ell(8, 8, 24, 3, 3, 3, '#ffcf5a', glow=True)
    for r, z, a, c in ((5.0, 24, .3, '#5a8ae8'), (7.0, 22, 2.4, '#e85a6a'), (6.2, 26, 4.4, '#6ac86a')):
        X, Y, Z = v._grid(); orbit = (np.abs(np.hypot(X - 8, Y - 8) - r) < .7) & (np.abs(Z - z) < .7); v._set(orbit, BRASS)
        v.ell(8 + np.cos(a) * r, 8 + np.sin(a) * r, z + 1, 1.5, 1.5, 1.5, c)
    v.rod((8, 8, 19), (8, 8, 21), .6, BRASS)


@piece('d_potion_shelf', 2, 1, 40, 'wall')
def _(v):
    for z in (14, 26): v.box(2, 0, z, 30, 5, z + 2, WALNUT); v.box(3, 0, z - 3, 5, 2, z, WALNUT); v.box(27, 0, z - 3, 29, 2, z, WALNUT)
    r = random.Random(8)
    for z in (16, 28):
        x = 4
        while x < 27:
            c = r.choice(('#e84a6a', '#5ac86a', '#9a5ae0', '#4aa8e8', '#e8b230')); h = r.randint(3, 6)
            v.cyl(x + 1, 2.5, 1.5, z, z + h, c, glow=r.random() < .4); v.box(x + 1, 2, z + h, x + 2, 3, z + h + 1, '#8a6a4a')
            x += r.choice((3, 4))


@piece('d_armchair', 1, 1, 30)
def _(v):
    """0.92.0: a wingback reading chair in plum velvet: a tall back with wings either side and a curved top, rolled arms, a plump seat
    cushion a shade lighter, a row of brass studs along its front rail, short turned walnut legs."""
    R = ('cloth_purple', 3); RL = ('cloth_purple', 4)
    for x in (2, 13):
        for y in (3, 13): v.box(x, y, 0, x + 1, y + 1, 3, ('wood_dark', 2))
    v.box(2, 3, 3, 14, 14, 8, R)
    v.box(3, 6, 8, 13, 14, 10, RL)
    v.box(2, 2, 8, 14, 6, 23, R); v.box(4, 2, 23, 12, 5, 25, R); v.box(6, 2, 25, 10, 4, 26, R)
    v.box(1, 3, 8, 3, 9, 22, R); v.box(13, 3, 8, 15, 9, 22, R)
    v.box(1, 8, 8, 3, 14, 13, R); v.box(13, 8, 8, 15, 14, 13, R)
    v.ycyl(13, 14, 2, 12, 1.6, RL); v.ycyl(13, 14, 14, 12, 1.6, RL)
    v.box(5, 4, 12, 11, 5, 21, ('cloth_purple', 2), flat=True)
    for x in (3, 5, 7, 9, 11, 13): v.box(x, 13, 5, x + 1, 14, 6, ('brass', 4), flat=True)


# ================================================================== STEAMPUNK WORKSHOP
def cog(v, cx, y0, y1, cz, r, col, teeth=8):
    X, Y, Z = v._grid(); d = np.hypot(X - cx, Z - cz); ang = np.arctan2(Z - cz, X - cx)
    tooth = (np.cos(ang * teeth) > .3) & (d < r + 1.4)
    m = ((d <= r) | tooth) & ~(d < r * .35) & (Y >= y0) & (Y < y1); v._set(m, col)


@piece('d_gear_clock', 2, 1, 40, 'wall')
def _(v):
    cog(v, 10, 0, 2, 28, 5, COPPER, 9); cog(v, 22, 0, 2, 18, 4, BRASS, 7); cog(v, 23, 0, 2, 30, 3, dk(COPPER), 6)
    X, Y, Z = v._grid(); face = (np.hypot(X - 16, Z - 22) < 7.4) & (Y >= 1) & (Y < 4); v._set(face, '#3a3a40')
    face2 = (np.hypot(X - 16, Z - 22) < 6.2) & (Y >= 3) & (Y < 5); v._set(face2, '#f4ecd8')
    v.paint('f', 15, 27, ['k', 'k', 'k', 'k', 'k'], {'k': '#2a1c18'}); v.paint('f', 16, 23, ['kkk'], {'k': '#2a1c18'})
    for a in range(12): v.paint('f', int(16 + np.cos(a * np.pi / 6) * 5.2), int(22 + np.sin(a * np.pi / 6) * 5.2), ['d'], {'d': '#6a6a76'})


@piece('d_pipe_lamp', 1, 1, 42)
def _(v):
    v.box(4, 5, 0, 12, 11, 2, '#3a3a40'); v.cyl(8, 8, 1.3, 2, 32, COPPER)
    for z in (8, 18, 28): v.cyl(8, 8, 2.0, z, z + 2, BRASS)
    v.cyl(8, 8, 4.0, 32, 34, '#3a3a40'); v.cyl(8, 8, 3.2, 34, 41, '#ffd070', glow=True); v.cyl(8, 8, 4.0, 41, 42, '#3a3a40')
    for x in (5, 11): v.box(x, 7, 34, x + 1, 9, 41, '#3a3a40')
    v.box(9, 7, 12, 13, 9, 14, BRASS); v.ell(13, 8, 13, 1.6, 1.6, 1.6, '#c0392b')


@piece('d_boiler', 1, 1, 42)
def _(v):
    v.box(2, 3, 0, 14, 13, 3, '#3a3a40'); v.cyl(8, 8, 5.4, 3, 28, COPPER); v.ell(8, 8, 28, 5.4, 5.4, 4, COPPER)
    for z in (8, 16, 24): v.cyl(8, 8, 5.8, z, z + 1, BRASS)
    v.cyl(8, 8, 1.2, 31, 36, BRASS); v.ell(8, 8, 37, 2, 2, 1.4, '#3a3a40')
    X, Y, Z = v._grid(); g = (np.hypot(X - 8, Z - 19) < 2.4) & (Y > 12) & (Y < 15); v._set(g, '#f4ecd8')
    v.paint('f', 8, 20, ['k', 'k'], {'k': '#c0392b'})
    v.rod((13, 8, 12), (15, 8, 12), 1, BRASS); v.box(14, 6, 10, 16, 10, 14, '#c0392b')


@piece('d_riveted_mat', 2, 2, 4, 'rug')
def _(v):
    v.box(1, 3, 0, 31, 29, 1, '#4a4a52'); v.box(3, 5, 0, 29, 27, 1, '#6a5a4a')
    for x in range(4, 29, 4):
        for y in (4, 27): v.paint('t', x, y, ['r'], {'r': BRASS})
    for y in range(8, 25, 4):
        for x in (2, 29): v.paint('t', x, y, ['r'], {'r': BRASS})
    X, Y, Z = v._grid(); d = np.hypot(X - 16, Y - 16); ang = np.arctan2(Y - 16, X - 16)
    m = (((d < 6.5) | ((np.cos(ang * 8) > .3) & (d < 8.2))) & (d > 2.6) & (Z < 1)); v._set(m, BRASS)


@piece('d_gauge_panel', 2, 1, 40, 'wall')
def _(v):
    v.box(3, 0, 12, 29, 3, 34, '#4a4a52')
    for x in range(4, 29, 4): v.paint('f', x, 33, ['r'], {'r': BRASS}); v.paint('f', x, 13, ['r'], {'r': BRASS})
    for cx, cz, r in ((10, 26, 4.2), (22, 26, 3.4), (16, 18, 3)):
        X, Y, Z = v._grid(); v._set((np.hypot(X - cx, Z - cz) < r + 1) & (Y >= 2) & (Y < 4), BRASS); v._set((np.hypot(X - cx, Z - cz) < r) & (Y >= 3) & (Y < 5), '#f4ecd8')
        v.paint('f', int(cx), int(cz) + 2, ['k', 'k'], {'k': '#c0392b'})
    v.rod((3, 3, 20), (0, 3, 20), 1.2, COPPER); v.rod((29, 3, 16), (32, 3, 16), 1.2, COPPER)
    v.box(25, 2, 14, 28, 5, 17, '#c0392b')


@piece('d_automaton', 1, 1, 50)
def _(v):
    b = BRASS; c = COPPER
    v.cyl(8, 8, 5, 0, 3, '#3a3a40')
    for x in (6, 10): v.box(x - 1, 7, 3, x + 1, 9, 16, c); v.ell(x, 8, 4, 1.6, 2, 1.2, b)
    v.box(4, 5, 16, 12, 11, 30, b); v.box(5, 10, 20, 11, 11, 27, '#3a3a40'); cog(v, 8, 10, 12, 23.5, 2.2, c, 6)
    for x in (2.5, 13.5): v.rod((x, 8, 28), (x, 9, 18), 1.2, c); v.ell(x, 9, 17, 1.5, 1.5, 1.5, b)
    v.box(5, 6, 30, 11, 10, 31, '#3a3a40'); v.ell(8, 8, 35, 3.6, 3.4, 3.6, b)
    v.paint('f', 6, 36, ['g.g'], {'g': '#7af0ff'}, glow=True); v.cyl(8, 8, .6, 38, 43, c); v.ell(8, 8, 43.5, 1, 1, 1, '#e84a3a', glow=True)


@piece('d_tinker_table', 2, 1, 32)
def _(v):
    legs4(v, 2, 4, 30, 12, 13, WALNUT); v.box(1, 3, 13, 31, 13, 15, OAK)
    v.box(4, 5, 4, 28, 11, 5, WALNUT)
    cog(v, 9, 7, 9, 18.5, 3.2, BRASS, 8); cog(v, 15, 7, 9, 17.5, 2.2, COPPER, 6)
    v.box(20, 6, 15, 27, 11, 17, '#3a3a40'); v.box(21, 7, 17, 24, 10, 20, '#c0392b')
    v.rod((5, 9, 15.5), (10, 11, 15.5), .5, '#8a8a96'); v.ell(26, 6, 18, 1.4, 1.4, 1.4, '#7af0ff', glow=True)
    v.box(5, 5, 5, 9, 10, 9, '#9a7444'); v.box(22, 5, 5, 26, 10, 8, '#6a6a76')


@piece('d_airship_model', 2, 1, 46)
def _(v):
    v.box(12, 5, 0, 20, 11, 2, WALNUT); v.cyl(16, 8, .9, 2, 20, BRASS)
    for x0 in range(3, 30):
        t = (x0 - 3) / 26; r = 6.0 * np.sqrt(max(0, 1 - (2 * t - 1) ** 2)) + .5
        v.rod((x0, 8, 34), (x0 + 1, 8, 34), r, '#e84a3a' if ((x0 - 3) // 4) % 2 == 0 else '#f4ecd8')
    v.box(1, 7, 36, 6, 9, 42, '#8a6a4a'); v.box(1, 7, 29, 5, 9, 33, '#8a6a4a')                     # tail fins
    v.box(11, 6, 21, 21, 10, 25, OAK); v.paint('f', 12, 23, ['w.w.w.w.w'], {'w': '#ffe080'}, glow=True)
    for x in (12, 20): v.box(x, 8, 25, x + 1, 9, 29, '#5a4a3a')
    cog(v, 22.5, 7, 9, 23, 1.8, BRASS, 6)


# ================================================================== ROYAL
@piece('d_red_runner', 1, 3, 4, 'rug')
def _(v):
    v.box(2, 0, 0, 14, 48, 1, GOLD); v.box(3, 0, 0, 13, 48, 1, VELVET); v.box(5, 0, 0, 11, 48, 1, VELVET2)
    for y in range(4, 48, 8): v.paint('t', 7, y, ['.g.', 'ggg', '.g.'], {'g': GOLD})


@piece('d_throne', 1, 1, 46)
def _(v):
    g = GOLD2
    v.box(2, 4, 0, 14, 14, 3, g); v.box(3, 5, 3, 13, 13, 9, VELVET); v.box(3, 3, 9, 13, 6, 36, g)
    v.box(4, 5, 12, 12, 6, 34, VELVET); v.ell(8, 4.5, 37, 5, 1.5, 3, g); v.ell(8, 4.5, 41, 1.6, 1.4, 1.6, '#e84a6a', glow=True)
    for x in (1, 13): v.box(x, 5, 9, x + 2, 14, 16, g); v.ell(x + 1, 13, 16, 1.6, 1.6, 1.6, g)
    v.box(3, 6, 9, 13, 13, 10, VELVET2)


@piece('d_royal_banner', 1, 1, 40, 'wall')
def _(v):
    v.rod((1, 2, 35), (15, 2, 35), .8, GOLD2); v.ell(1, 2, 35, 1.2, 1.2, 1.2, GOLD); v.ell(15, 2, 35, 1.2, 1.2, 1.2, GOLD)
    v.box(3, 0, 12, 13, 2, 35, '#2a3a8a')
    v.paint('f', 3, 34, ['gggggggggg'] + ['g........g'] * 18 + ['gg......gg', '.gg....gg.', '..gg..gg..', '...gggg...'], {'g': GOLD})
    v.cut(3, 0, 12, 8, 2, 13); v.cut(8, 0, 12, 13, 2, 13)
    X, Y, Z = v._grid(); v.m[(np.abs(X - 7.5) + np.abs(Z - 13.5) > 5) & (Z < 18)] = -1                      # the banner's foot cut to a point
    v.paint('f', 5, 28, ['..y..', '.yyy.', 'yyyyy', '.y.y.', 'yyyyy'], {'y': GOLD})


@piece('d_tapestry', 3, 1, 40, 'wall')
def _(v):
    v.rod((1, 2, 35), (47, 2, 35), 1, WALNUT)
    v.box(3, 0, 9, 45, 2, 35, '#7a2a3a')
    v.paint('f', 3, 34, ['g' * 42] + ['g' + '.' * 40 + 'g'] * 24 + ['g' * 42], {'g': GOLD})
    rows = ['......................................',
            '.........cccc.............bb..........',
            '........cccccc...........bbbb.........',
            '.......cc.cc.cc...........bb..........',
            '......cc..cc..cc..........bb..........',
            '..........cc..............bb...gg.....',
            '....hhhhhhhhhhhhhh.......bbbb.gggg....',
            '...hhhhhhhhhhhhhhhh.....bbbbbbgggg....',
            '...hh..h....h..hhhh....bbbbbbb.gg.....',
            '...hh..h....h..hh.......b.bb.b........',
            '...hh..h....h..hh.........bb..........',
            '....................ffff..bb.ffff......',
            '...........ffff....ffffff.bbffffff.....',
            'ffff......ffffff..ffffffffffffffffff..f',
            'fffffffffffffffffffffffffffffffffffffff',
            '......................................',
            '..y.....y.....y.....y.....y.....y.....',
            '.yyy...yyy...yyy...yyy...yyy...yyy....',
            '..y.....y.....y.....y.....y.....y.....']
    v.paint('f', 5, 32, rows, {'c': '#e8d8a0', 'h': '#3a5a8a', 'b': '#e8b230', 'g': '#e84a3a', 'f': '#3a7a4a', 'y': GOLD})
    for x in range(4, 45, 3): v.box(x, 0, 7, x + 1, 2, 9, GOLD)


@piece('d_gilt_candelabrum', 1, 1, 52)
def _(v):
    """0.92.0: a tall gilded floor candelabrum: three claw feet, a long fluted stem with two knops, a drip pan, and a crown of four arms
    round a taller middle candle."""
    g = ('gold', 4); gd = ('gold', 3)
    for a in range(3):
        ex, ey = 8 + np.cos(a * 2.1 + .5) * 4.5, 8 + np.sin(a * 2.1 + .5) * 4.0; v.rod((8, 8, 4), (ex, ey, 0.5), .9, gd)
    v.cyl(8, 8, 2.4, 3, 6, g); v.cyl(8, 8, 1.1, 6, 36, g); v.ell(8, 8, 14, 2.2, 2.2, 1.4, g); v.ell(8, 8, 26, 1.8, 1.8, 1.2, g)
    v.cyl(8, 8, 4.2, 36, 37, gd)
    for a in range(4):
        ex, ey = 8 + np.cos(a * np.pi / 2 + .6) * 5, 8 + np.sin(a * np.pi / 2 + .6) * 3.6
        v.rod((8, 8, 36), (ex, ey, 38), .55, g); v.cyl(ex, ey, 1.4, 38, 39, g); candle(v, ex, ey, 39, 4)
    v.cyl(8.5, 8.5, 1.8, 37, 38, g); candle(v, 8.5, 8.5, 38, 7)

@piece('d_urn', 1, 1, 40)
def _(v):
    m = '#e8e0d0'
    v.box(3, 4, 0, 13, 12, 3, m); v.box(4, 5, 3, 12, 11, 16, m); v.box(3, 4, 16, 13, 12, 18, m)
    v.cyl(8, 8, 2.0, 18, 20, '#2a5a8a'); v.ell(8, 8, 25, 4.6, 4.6, 5.4, '#2a5a8a'); v.cyl(8, 8, 2.2, 29, 33, '#2a5a8a'); v.cyl(8, 8, 3, 32, 34, '#2a5a8a')
    v.paint('f', 4, 26, ['ggggggggg', '.........', 'g.g.g.g.g'], {'g': GOLD}); v.paint('f', 6, 14, ['gggg'], {'g': GOLD})
    for x, c in ((7, '#ff6a8a'), (9, '#ffffff'), (8, '#ffe070')): v.ell(x, 8, 35.5 + (x % 2), 1.6, 1.6, 1.6, c)


@piece('d_crown_case', 1, 1, 40)
def _(v):
    v.box(3, 4, 0, 13, 12, 3, WALNUT); v.box(4, 5, 3, 12, 11, 18, WALNUT); v.box(2, 3, 18, 14, 13, 20, GOLD2)
    v.paint('f', 5, 15, ['gggggg', 'g....g', 'g....g', 'g....g', 'gggggg'], {'g': GOLD})
    v.ell(8, 8, 21, 5.2, 4.4, 2.2, VELVET2); for_ = [(3.5, 4), (12.5, 4), (3.5, 12), (12.5, 12)]
    for x, y in for_: v.ell(x, y, 21, 1, 1, 1, GOLD)
    X, Y, Z = v._grid(); band = (np.abs(np.hypot(X - 8, (Y - 8) * 1.2) - 3.2) < .9) & (Z >= 22) & (Z < 26); v._set(band, GOLD)
    for a in range(6): v.ell(8 + np.cos(a * 1.05) * 3.2, 8 + np.sin(a * 1.05) * 2.6, 27, .8, .8, 1.6, GOLD)
    v.ell(8, 10.8, 24, .9, .6, .9, '#e84a6a', glow=True); v.ell(5.2, 10, 24, .7, .6, .7, '#5a8ae8', glow=True); v.ell(10.8, 10, 24, .7, .6, .7, '#6ac86a', glow=True)


@piece('d_gilt_mirror', 1, 1, 40, 'wall')
def _(v):
    X, Y, Z = v._grid()
    v._set((((X - 8) / 6.2) ** 2 + ((Z - 23) / 10.5) ** 2 <= 1) & (Y >= 0) & (Y < 3), GOLD)
    v._set((((X - 8) / 4.6) ** 2 + ((Z - 23) / 8.8) ** 2 <= 1) & (Y >= 2) & (Y < 4), '#c8dce8')
    v.paint('f', 5, 28, ['ww', 'w.', '..', '.w'], {'w': '#ffffff'}); v.ell(8, 2, 34, 1.8, 1.4, 1.8, GOLD)


@piece('d_armor', 1, 1, 46)
def _(v):
    s = '#b8c4d0'
    v.box(3, 5, 0, 13, 12, 2, WALNUT)
    for x in (6, 10): v.box(x - 1, 7, 2, x + 1, 10, 17, s); v.box(x - 2, 6, 2, x + 2, 11, 4, dk(s))
    v.box(4, 6, 17, 12, 11, 30, s); v.paint('f', 5, 28, ['.ssss.', 's.ss.s', 'ssssss'], {'s': lt(s)})
    v.box(4, 6, 17, 12, 11, 19, '#6a4a30'); v.paint('f', 7, 18, ['gg'], {'g': GOLD})
    for x in (2, 14): v.ell(x, 8.5, 28, 2.4, 2.4, 2, s); v.box(x - 1, 7, 18, x + 1, 10, 27, s)
    v.ell(8, 8.5, 34, 3.2, 3.2, 4, s); v.paint('f', 6, 35, ['kkkk'], {'k': '#2a2a32'}); v.box(7, 7, 38, 9, 10, 42, '#c0392b')
    v.rod((14, 9, 2), (14, 9, 40), .6, '#8a6a4a'); v.ell(14, 9, 41.5, 1.1, 1.1, 2, s)


# ================================================================== CARD HALL OF FAME
@piece('d_framed_card', 1, 1, 40, 'wall')
def _(v):
    v.box(3, 0, 14, 13, 2, 32, GOLD2); v.box(4, 1, 15, 12, 3, 31, PAPER); v.box(5, 2, 20, 11, 4, 30, '#9a5ae0')
    v.paint('f', 5, 29, ['..yy..', '.yyyy.', 'yyyyyy', '.y..y.'], {'y': '#ffd04a'})
    v.paint('f', 5, 18, ['kkkkk.', 'kkk...'], {'k': '#3a3a46'}); v.box(7, 1, 32, 9, 2, 34, GOLD2)


@piece('d_poster', 1, 1, 40, 'wall')
def _(v):
    v.box(2, 0, 12, 14, 1, 34, '#f4ecd8')
    v.paint('f', 2, 33, ['rrrrrrrrrrrr', 'rrrrrrrrrrrr', 'rrrrrrrrrrrr', 'rrrrrrrrrrrr', '............', '...bbbbbb...', '..bbyyyybb..', '..byyyyyyb..',      # 0.92.0: no words: a red
                         '..byykkyyb..', '..byyyyyyb..', '..bbyyyybb..', '...bbbbbb...', '............', '..rrrrrrrr..', '..rrrrrrrr..', '............', '............',   # band, the champion's
                         'gggggggggggg', 'gggggggggggg', 'gggggggggggg', '............'],                                                                     # crest, a gold foot
            {'r': '#c0392b', 'w': '#ffffff', 'b': '#3a6ad0', 'y': '#ffd04a', 'k': '#3a3a46', 'g': '#e8b230'})
    for x in (2, 13): v.paint('f', x, 33, ['p'], {'p': '#c0c0c8'})


@piece('d_trophy_case', 2, 1, 46)
def _(v):
    v.box(2, 3, 0, 30, 13, 8, WALNUT); v.box(1, 2, 8, 31, 14, 9, GOLD2)
    v.box(2, 3, 9, 30, 5, 36, '#3a2a4a')                                                                # the dark back of the case
    v.box(2, 3, 36, 30, 13, 38, WALNUT); v.box(3, 3, 22, 29, 12, 23, '#c8e8f4')                         # its top and a glass shelf
    for x in (2, 29):
        for y in (3, 12): v.box(x, y, 9, x + 1, y + 1, 36, GOLD2)
    for cx, z, c in ((8, 9, GOLD), (16, 9, '#c8d0d8'), (24, 9, '#d88a4a'), (11, 23, GOLD), (21, 23, '#c8d0d8')):
        v.box(cx - 2, 7, z, cx + 2, 10, z + 2, WALNUT); v.cyl(cx, 8.5, .8, z + 2, z + 5, c); v.cyl(cx, 8.5, 2.4, z + 5, z + 10, c, taper=-.3)
        v.box(cx - 4, 8, z + 7, cx - 2, 9, z + 9, c); v.box(cx + 3, 8, z + 7, cx + 5, 9, z + 9, c)
    v.paint('f', 4, 34, ['w', 'w', '.', 'w'], {'w': '#ffffff'}, lim=(12, 13)); v.paint('f', 27, 20, ['w', 'w'], {'w': '#ffffff'}, lim=(12, 13))


@piece('d_plaque', 1, 1, 40, 'wall')
def _(v):
    v.box(3, 0, 13, 13, 3, 31, WALNUT); v.box(4, 2, 15, 12, 4, 29, '#7a3a4a')
    v.cyl(8, 3.5, 1, 21, 24, GOLD); v.cyl(8, 3.5, 2.6, 24, 28, GOLD, taper=-.3); v.box(6, 3, 20, 10, 5, 21, GOLD)
    v.paint('f', 5, 18, ['gggggg', 'g....g', 'gggggg'], {'g': GOLD})


@piece('d_champion_rug', 3, 2, 4, 'rug')
def _(v):
    v.box(1, 2, 0, 47, 30, 1, GOLD); v.box(2, 3, 0, 46, 29, 1, '#1e4a6a'); v.box(4, 5, 0, 44, 27, 1, '#2a6a8a')
    for i, c in enumerate(CARDS):
        x = 8 + i * 7; v.box(x, 7, 0, x + 5, 15, 1, PAPER); v.box(x + 1, 8, 0, x + 4, 13, 1, c)
    v.paint('t', 20, 18, ['..g.g.g..', '..ggggg..', '..ggggg..', '.........', '.ggggggg.'], {'g': GOLD})
    for x in range(3, 46, 2): v.box(x, 0, 0, x + 1, 2, 1, '#e8dcc0'); v.box(x, 30, 0, x + 1, 32, 1, '#e8dcc0')


@piece('d_mascot', 1, 1, 46)
def _(v):
    v.box(4, 8, 0, 12, 12, 2, '#8a6a4a')
    rows = ['....oo....oo..', '...oooo..oooo.', '...ooooooooooo', '..oooooooooooo', '..ooowoooowooo', '..ooobooooboo.', '..oooooooooooo', '..oooopppooooo', '...ooooooooo..',
            '....oooooooo..', '...yyyyyyyyy..', '..yyyyyyyyyyy.', '.oyyyyyyyyyyyo', '.oyyyyyyyyyyyo', '..yyyyyyyyyyy.', '..yyyyyyyyyyy.', '...yyyyyyyyy..',
            '...oo.....oo..', '...oo.....oo..', '..ooo.....ooo.', 'cccccccccccccc', 'rrrrrrrrrrrrrr', 'rwwrwwrwwrwwrr', 'rrrrrrrrrrrrrr', 'cccccccccccccc', 'cccccccccccccc',
            'cccccccccccccc', 'cccccccccccccc', 'cccccccccccccc', 'cccccccccccccc', 'cccccccccccccc', 'cccccccccccccc']
    pal = {'o': '#ff9a3a', 'w': '#ffffff', 'b': '#1a1a22', 'p': '#e85a6a', 'y': '#ffe0a0', 'r': '#c0392b', 'c': '#d8c8a8'}
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in pal: v.box(1 + i, 9, 33 - j, 2 + i, 10, 34 - j, pal[ch])
    v.box(7, 8, 2, 9, 9, 20, '#8a6a4a')


@piece('d_big_plush', 2, 2, 44)
def _(v):
    f, b = '#8ad0f0', '#f4ecd8'
    v.ell(16, 18, 12, 11, 9, 11, f); v.ell(16, 24, 11, 7, 3.4, 8, b)
    v.ell(16, 18, 28, 9.5, 8, 8.5, f)
    for s in (-1, 1): v.ell(16 + s * 7, 17, 36, 2.8, 2.4, 4.4, f); v.ell(16 + s * 7, 18.5, 36, 1.4, 1.2, 2.6, '#ffb0c0')
    for s in (-1, 1): v.ell(16 + s * 8, 24, 4, 3.6, 4, 3.2, f); v.ell(16 + s * 10, 20, 14, 3.4, 3, 4.6, f)
    v.paint('f', 10, 31, ['.kk.......kk.', 'kwkk.....kwkk', 'kkkk.....kkkk', '.kk.......kk.', '.............', '.....pp.p....', '......pp.....'], {'k': '#1a1a22', 'w': '#ffffff', 'p': '#e85a6a'})
    v.paint('f', 8, 26, ['rr', 'rr'], {'r': '#ff9ab0'}); v.paint('f', 22, 26, ['rr', 'rr'], {'r': '#ff9ab0'})
    v.ell(28, 12, 6, 3, 4, 2.4, f); v.ell(30, 9, 8, 2, 2.4, 2.4, f)


@piece('d_creature_statue', 2, 2, 62)
def _(v):
    st, lt_ = '#9a9aa6', '#b8b8c4'
    v.box(3, 8, 0, 29, 28, 4, '#7a7a86'); v.box(5, 10, 4, 27, 26, 12, st)
    v.paint('f', 9, 10, ['gggggggggggggg', 'gkkkkkkkkkkkkg', 'gggggggggggggg'], {'g': GOLD, 'k': '#7a5a10'})
    v.ell(16, 18, 19, 7, 5, 6, lt_)                                                                   # body, crouched
    for x in (11, 21): v.box(x - 2, 20, 12, x + 2, 24, 16, lt_); v.ell(x, 23, 13, 2.4, 2, 1.6, st)
    v.rod((16, 18, 22), (16, 21, 32), 3, lt_); v.ell(16, 22, 35, 4, 4.6, 3.6, lt_); v.ell(16, 26, 34, 2.4, 2.6, 2, st)
    for s in (-1, 1): v.rod((16 + s * 2.4, 21, 38), (16 + s * 4, 19, 43), .9, st)
    for s in (-1, 1):                                                                                 # wings swept up
        v.rod((16 + s * 4, 16, 24), (16 + s * 11, 14, 38), 1.1, st)
        for k in range(4): v.rod((16 + s * (5 + k * 1.6), 16, 24 + k), (16 + s * (9 + k * .6), 14.5, 34 + k), 1.5, lt_)
    v.rod((16, 13, 16), (8, 11, 13), 1.6, lt_); v.rod((8, 11, 13), (4, 13, 15), 1.1, lt_)
    v.paint('f', 14, 36, ['k.k'], {'k': '#e84a3a'}, glow=True)


@piece('d_neon_sign', 3, 1, 40, 'wall')
def _(v):
    v.box(2, 0, 14, 46, 2, 34, '#2a2232')
    p, y, b = '#ff6ab8', '#ffe070', '#6ae0ff'
    v.paint('f', 2, 33, frame_rows(44, 20, 'p'), {'p': p}, glow=True)
    rows = ['....yyyyyyy.........yyyyyyy....',                                                                 # 0.92.0: no words in the art: two cards fanned
            '....y.....y.........y.....y....',                                                                 # in glowing tube, a star between them
            '....y.....y....b....y.....y....',
            '....y..b..y...bbb...y..y..y....',
            '....y.bbb.y..bbbbb..y.yyy.y....',
            '....y..b..y....b....y..y..y....',
            '....y.....y.........y.....y....',
            '....yyyyyyy.........yyyyyyy....']
    v.paint('f', 7, 30, rows, {'y': y, 'b': b}, glow=True)
    v.paint('f', 10, 21, ['b.b.b.b.b.b.b.b.b.b.b.b.b.b'], {'b': b}, glow=True)


@piece('d_jukebox', 1, 1, 46)
def _(v):
    w = '#7a2a2a'
    v.box(1, 4, 0, 15, 13, 26, w)
    X, Y, Z = v._grid(); arch = ((X - 8) ** 2 + ((Z - 26) * 1.0) ** 2 <= 49) & (Z >= 26) & (Y >= 4) & (Y < 13); v._set(arch, w)
    v._set(((X - 8) ** 2 + (Z - 26) ** 2 <= 49) & ((X - 8) ** 2 + (Z - 26) ** 2 > 30) & (Z >= 25) & (Y >= 12) & (Y < 14), '#ffb040', True)
    v._set(((X - 8) ** 2 + (Z - 26) ** 2 <= 20) & (Z >= 22) & (Y >= 12) & (Y < 13), '#3a2a4a')
    v.paint('f', 4, 29, ['..rrrrr..', '.r.....r.', 'r..ggg..r', 'r.g.k.g.r', 'r..ggg..r'], {'r': '#ff6ab8', 'g': '#c8a060', 'k': '#1a1a22'}, glow=True)
    for x in (1, 14): v.box(x, 12, 2, x + 1, 14, 25, '#6ae0ff', glow=True)
    v.box(3, 12, 3, 13, 14, 18, '#3a2020')
    for x in range(4, 13, 2): v.box(x, 13, 4, x + 1, 14, 17, '#c8a060')
    v.box(3, 12, 19, 13, 14, 21, '#e8b230'); v.paint('f', 4, 20, ['k.k.k.k.k'], {'k': '#3a2a22'})
    v.box(0, 3, 0, 16, 14, 2, '#3a2020')


@piece('d_card_pedestal', 1, 1, 40)
def _(v):
    m = '#e8e0d0'
    v.box(3, 4, 0, 13, 12, 2, m); v.box(4, 5, 2, 12, 11, 18, m, seam=('x', 3)); v.box(3, 4, 18, 13, 12, 20, m)
    v.box(4, 5, 20, 12, 11, 21, VELVET); v.box(5, 7, 21, 11, 9, 22, GOLD2)
    v.box(5, 7, 22, 11, 8, 31, CARDBACK); v.box(5, 8, 22, 11, 9, 31, GOLD); v.box(6, 8, 23, 10, 9, 30, '#e8e0ff')
    v.paint('f', 6, 29, ['pppp', 'pyyp', 'pyyp', 'pppp', '....', 'kkk.', '....'], {'p': '#9a5ae0', 'y': '#ffd04a', 'k': '#3a3a46'}, lim=(8, 9))


# ================================================================== WINTERFEST
@piece('d_fir_tree', 1, 1, 50)
def _(v):
    v.box(4, 5, 0, 12, 11, 4, '#c0392b'); v.box(4, 7, 0, 12, 9, 4, GOLD)
    v.cyl(8, 8, 1, 4, 8, '#6a4a30')
    for z0, r in ((8, 7.2), (17, 5.8), (25, 4.4), (32, 3)): v.cyl(8, 8, r, z0, z0 + 10, '#2a6a3a', taper=.85)
    v.speck(21, ['#3a8a4a', '#1e5a2e'], 0, 0, 8, 16, 16, 44, .4)
    r = random.Random(2)
    for i in range(10):
        z = r.randint(10, 36); rr = max(1.5, 7 - (z - 8) * .17); a = r.uniform(.3, 2.8)
        v.ell(8 + np.cos(a) * rr, 8 + np.sin(a) * rr, z, .9, .9, .9, r.choice(('#e84a3a', '#ffe070', '#5a8ae8', '#e8e8f0')), glow=i % 3 == 0)
    v.ell(8, 8, 43, 1.6, 1.2, 1.8, '#ffe070', glow=True)


@piece('d_gift_pile', 1, 1, 22)
def _(v):
    for x0, y0, x1, y1, z1, c, rb in ((2, 6, 9, 13, 6, '#c0392b', GOLD), (8, 4, 14, 10, 8, '#2a6a9a', '#f4ecd8'), (4, 3, 9, 8, 12, '#3a8a4a', '#e84a3a'), (10, 10, 14, 14, 4, '#9a5ae0', GOLD)):
        z0 = 0 if z1 <= 8 else 6
        v.box(x0, y0, z0, x1, y1, z1, c); mx = (x0 + x1) // 2; my = (y0 + y1) // 2
        v.box(mx, y0, z0, mx + 1, y1, z1, rb); v.box(x0, my, z0, x1, my + 1, z1, rb); v.ell(mx + .5, my + .5, z1 + .6, 1.4, 1, .8, rb)


@piece('d_garland', 3, 1, 40, 'wall')
def _(v):
    for i in range(48):
        z = 32 - 6 * np.sin(np.pi * (i % 24) / 24) if i < 48 else 0
        v.ell(i, 2, z, 1.9, 1.4, 1.6, '#2a6a3a' if i % 3 else '#3a8a4a')
    for i in range(3, 46, 4):
        z = 32 - 6 * np.sin(np.pi * (i % 24) / 24) - 1.5
        v.ell(i, 3.4, z, .9, .7, .9, ('#e84a3a', '#ffe070', '#5a8ae8')[i % 3], glow=True)
    for x in (0, 24, 47): v.ell(x, 3, 32, 2.2, 1.4, 2, '#c0392b'); v.paint('f', x, 31, ['r'], {'r': '#ffe070'})


@piece('d_snow_globe', 1, 1, 30)
def _(v):
    v.cyl(8, 8, 4.6, 0, 5, WALNUT); v.cyl(8, 8, 5, 4, 6, GOLD2)
    v.ell(8, 8, 12, 5, 5, 5.4, '#d8eef8'); v.cyl(8, 8, 3.8, 6, 8, '#ffffff')
    v.cyl(8, 8, 2.2, 8, 13, '#2a6a3a', taper=.9); v.paint('f', 5, 15, ['w.w..', '..w.w', 'w....'], {'w': '#ffffff'})


@piece('d_candle_cluster', 1, 1, 24)
def _(v):
    v.cyl(8, 8, 6, 0, 2, '#6a6a76'); v.cyl(8, 8, 6.4, 1, 2, '#8a8a96')
    for x, y, h in ((5, 6, 9), (10.5, 6.5, 6), (8, 10.5, 4), (4.5, 10.5, 3), (11.5, 10.5, 7)): candle(v, x, y, 2, h)


@piece('d_wreath', 1, 1, 40, 'wall')
def _(v):
    for a in range(18):
        ang = a * np.pi / 9
        v.ell(8 + np.cos(ang) * 4.6, 2, 24 + np.sin(ang) * 4.6, 2, 1.5, 2, '#2a6a3a' if a % 2 else '#3a8a4a')
    for a in (1, 5, 8, 12, 15): v.ell(8 + np.cos(a * np.pi / 9) * 4.6, 3.4, 24 + np.sin(a * np.pi / 9) * 4.6, .9, .7, .9, '#e84a3a')
    v.ell(8, 3, 18.5, 2.4, 1.2, 1.4, '#c0392b'); v.box(6, 2, 15, 7, 3, 18, '#c0392b'); v.box(9, 2, 15, 10, 3, 18, '#c0392b')


# ================================================================== HARVEST
@piece('d_pumpkins', 1, 1, 22)
def _(v):
    for cx, cy, r, z in ((6, 9, 4, 3.6), (11, 7, 3.2, 3), (9, 12, 2.6, 2.4), (8, 6, 3, 9.5)):
        v.ell(cx, cy, z, r, r * .9, r * .8, '#e87a2a')
        for a in range(6): v.paint('t', int(cx + np.cos(a) * r * .5), int(cy + np.sin(a) * r * .5), ['d'], {'d': '#c85a1a'})
        v.box(int(cx), int(cy), int(z + r * .8), int(cx) + 1, int(cy) + 1, int(z + r * .8) + 2, '#5a7a2a')
    v.rod((8, 6, 13), (11, 7, 14), .5, LEAF)


@piece('d_hay_bale', 2, 1, 22)
def _(v):
    h = '#e0c068'
    v.box(2, 4, 0, 30, 13, 11, ('straw', 3), seam=('z', 3))                                               # 0.92.0: the straw in clean layers, not specks
    for x in (9, 22): v.box(x, 3, 0, x + 1, 14, 12, '#a86a2a')
    v.box(5, 7, 11, 11, 12, 12, '#c0392b'); v.box(6, 8, 12, 10, 11, 13, '#c0392b')                    # a folded blanket


@piece('d_corn_sheaf', 1, 1, 40, 'wall')
def _(v):
    for x, c in ((5, '#f0c040'), (8, '#e8a030'), (11, '#f0d060')):
        v.rod((8, 2, 32), (x, 2.5, 16), 1.7, c); v.speck(x, [dk(c)], x - 2, 0, 15, x + 3, 5, 32, .4)
        v.rod((8, 2, 33), (x + (x - 8) * .6, 3, 26), .5, '#c8b070')
    v.box(6, 1, 30, 10, 4, 33, '#c0392b')


@piece('d_fruit_barrel', 1, 1, 26)
def _(v):
    v.cyl(8, 8, 5.2, 0, 13, OAK, taper=-.08); v.cyl(8, 8, 5.6, 2, 4, IRON); v.cyl(8, 8, 5.6, 10, 12, IRON)
    r = random.Random(9)
    for i in range(14):
        a = r.uniform(0, 6.28); d = r.uniform(0, 3.6)
        v.ell(8 + np.cos(a) * d, 8 + np.sin(a) * d, 13 + r.uniform(0, 2), 1.6, 1.6, 1.6, r.choice(('#d8302a', '#e85a2a', '#8ac040', '#f0c040')))


@piece('d_scarecrow', 1, 1, 50)
def _(v):
    v.box(4, 6, 0, 12, 10, 2, '#8a6a4a'); v.box(7, 7, 2, 9, 9, 30, '#8a6a4a'); v.box(1, 7, 26, 15, 9, 28, '#8a6a4a')
    v.box(4, 6, 16, 12, 10, 30, '#5a7ab0'); v.box(4, 6, 16, 12, 10, 18, '#8a5a3a')
    v.paint('f', 5, 28, ['r.r.r.r', '.r.r.r.', 'r.r.r.r'], {'r': '#c0392b'})
    v.box(1, 6, 25, 5, 10, 29, '#5a7ab0'); v.box(11, 6, 25, 15, 10, 29, '#5a7ab0')
    for x in (1, 14): v.rod((x, 8, 26), (x - .5 if x < 8 else x + .5, 8, 23), .7, '#e0c068')
    v.ell(8, 8, 34, 3.4, 3.2, 3.6, '#e8d8b0'); v.paint('f', 6, 35, ['k.k', '...', 'kkk'], {'k': '#3a2a22'})
    v.cyl(8, 8, 5, 37, 38, '#a86a2a'); v.cyl(8, 8, 2.6, 38, 42, '#a86a2a')


# ================================================================== PLAIN PIECES (no set)
@piece('d_woven_rug', 2, 2, 4, 'rug')
def _(v):
    v.box(2, 4, 0, 30, 28, 1, '#a85a3a'); v.box(4, 6, 0, 28, 26, 1, '#e8d0a0'); v.box(6, 8, 0, 26, 24, 1, '#c8703a')
    for y in range(10, 23, 4): v.box(8, y, 0, 24, y + 1, 1, '#e8d0a0')
    for x in range(3, 30, 2): v.box(x, 2, 0, x + 1, 4, 1, '#e8d0a0'); v.box(x, 28, 0, x + 1, 30, 1, '#e8d0a0')


@piece('d_runner', 1, 3, 4, 'rug')
def _(v):
    v.box(2, 1, 0, 14, 47, 1, '#3a5a7a'); v.box(3, 2, 0, 13, 46, 1, '#5a7a9a')
    for y in range(4, 46, 6): v.paint('t', 6, y, ['.w.', 'w.w', '.w.'], {'w': '#e8dcc0'})
    for x in range(3, 14, 2): v.box(x, 0, 0, x + 1, 1, 1, '#e8dcc0'); v.box(x, 47, 0, x + 1, 48, 1, '#e8dcc0')


@piece('d_wall_clock', 1, 1, 40, 'wall')
def _(v):
    X, Y, Z = v._grid(); r = np.hypot(X - 8, Z - 25)
    v._set((r <= 5.6) & (Y >= 0) & (Y < 3), WALNUT); v._set((r <= 4.4) & (Y >= 2) & (Y < 4), CREAM)
    v.paint('f', 8, 28, ['k', 'k', 'k'], {'k': '#2a1c18'}); v.paint('f', 8, 25, ['kk'], {'k': '#2a1c18'})
    for a in range(4): v.paint('f', int(8 + np.cos(a * np.pi / 2) * 3.6), int(25 + np.sin(a * np.pi / 2) * 3.6), ['d'], {'d': '#6a5a4a'})
    v.box(7, 0, 12, 9, 2, 20, WALNUT); v.ell(8, 2, 13, 1.8, 1, 1.8, BRASS)


@piece('d_wall_shelf', 2, 1, 40, 'wall')
def _(v):
    v.box(2, 0, 20, 30, 6, 22, OAK); v.box(4, 0, 16, 6, 3, 20, WALNUT); v.box(26, 0, 16, 28, 3, 20, WALNUT)
    for cx, c in ((7, '#b8603a'), (25, '#5a8ae8')):
        v.cyl(cx, 3, 2.4, 22, 26, c); leafball(v, cx, 3, 28, 2.8, LEAF2, cx, '#ffe070' if cx > 10 else None, rz=2.2)
    for x, h, c in ((12, 6, '#8a2a3a'), (14, 7, '#2a4a8a'), (16, 6, '#3a6a3a'), (18, 5, '#a8823a')): v.box(x, 1, 22, x + 2, 5, 22 + h, c)
    v.box(20, 1, 22, 21, 5, 25, '#6a3a8a')


@piece('d_side_table', 1, 1, 30)
def _(v):
    legs4(v, 3, 4, 13, 12, 12, WALNUT); v.box(2, 3, 12, 14, 13, 14, WALNUT); v.box(4, 5, 5, 12, 11, 6, WALNUT)
    v.cyl(8, 8, 2, 14, 19, '#e8e0d0', taper=-.2); v.cyl(8, 8, 1.2, 19, 21, '#e8e0d0')
    for x, c in ((7, '#ff6a8a'), (9, '#ffe070')): v.ell(x, 8, 22.5, 1.5, 1.5, 1.5, c)
    v.box(10, 9, 14, 13, 12, 15, '#5a8ae8')


@piece('d_sofa', 2, 1, 28)
def _(v):
    cl = '#3a7a6a'
    v.box(2, 4, 0, 30, 14, 3, WALNUT); v.box(2, 4, 3, 30, 14, 9, cl)
    v.box(2, 2, 9, 30, 6, 22, cl); v.ell(16, 4, 21, 14, 2, 2, cl)
    for x in (1, 28): v.box(x, 3, 7, x + 3, 14, 15, cl); v.ell(x + 1.5, 9, 15, 1.6, 5, 1.4, lt(cl))
    for x in (4, 16): v.box(x, 6, 9, x + 12, 13, 11, lt(cl))
    v.box(6, 5, 11, 11, 7, 16, '#e8c060'); v.box(21, 5, 11, 26, 7, 16, '#e86a5a')                        # two cushions
    for x in (2, 28): v.box(x, 12, 0, x + 2, 14, 2, '#2a1c18')


@piece('d_realm_map', 2, 1, 40, 'wall')
def _(v):
    wall_board(v, 3, 29, 13, 34, '#e0cc98')
    v.rod((2, 2, 34), (30, 2, 34), 1, WALNUT); v.rod((2, 2, 13), (30, 2, 13), 1, WALNUT)
    v.paint('f', 5, 32, ['.....mmm............',
                         '....mmmmm....sss.....',
                         '...gg.mm....sssss....',
                         '..gggg......sssss....',
                         '..ggggg..r....ss..ww.',
                         '...gggggrrr......www.',
                         '....ggggg.r....yyyyw.',
                         '.....gggg.....yyyyyy.',
                         '..b...gg.....yyyyy...',
                         '.bbb..........yyy....',
                         '..b......x...........',
                         '......ggggg..........',
                         '.....ggggggg.........',
                         '......ggggg..........',
                         '..........ggg........',
                         '.........ggggg.......',
                         '..........ggg........'],
            {'m': '#8a8a96', 's': '#5a9ab8', 'g': '#7aa060', 'r': '#c0392b', 'w': '#e8e8f0', 'y': '#d8b060', 'b': '#5a8ab8', 'x': '#c0392b'})


@piece('d_window_box', 2, 1, 40, 'wall')
def _(v):
    v.box(4, 0, 15, 28, 3, 31, '#3a5a7a'); v.box(5, 2, 16, 27, 4, 30, '#9ad4f0')
    v.box(15, 2, 16, 17, 4, 30, '#3a5a7a'); v.box(5, 2, 22, 27, 4, 24, '#3a5a7a')
    v.paint('f', 6, 29, ['ww...', 'w....'], {'w': '#ffffff'})
    v.box(3, 0, 10, 29, 6, 15, '#b8603a'); v.box(4, 1, 14, 28, 5, 15, '#4a3426')
    r = random.Random(11)
    for i in range(12):
        x = 5 + i * 2; v.ell(x, 4, 16, 1.6, 1.6, 1.8, r.choice((LEAF, LEAF2)))
        v.box(x, 4, 17, x + 1, 5, 19, r.choice(('#ff6a8a', '#ffe070', '#ffffff', '#c080f0')))


@piece('d_umbrella_stand', 1, 1, 30)
def _(v):
    v.cyl(8, 8, 3.6, 0, 14, '#3a5a4a'); v.cyl(8, 8, 3.9, 12, 14, BRASS); v.cyl(8, 8, 2.8, 13, 14, '#1a1a22')
    for x, c, h in ((7, '#c0392b', 24), (9, '#2a4a8a', 22), (8, '#e8b230', 20)):
        v.rod((x, 8, 12), (x + (x - 8) * 1.6, 8, h), 1.3, c); v.rod((x + (x - 8) * 1.6, 8, h), (x + (x - 8) * 1.6 + 1, 8, h + 2), .6, WALNUT)


# ------------------------------------------------------------------ pack and write
# 0.92.0: what each piece that gives off light gives (Lighting.KINDS), from Decor.CATALOG's light pieces
LIGHT_KIND = {'d_barrel_table': 'candle', 'd_lantern_hook': 'lamp', 'd_hearth': 'hearth', 'd_lighthouse': 'lamp', 'd_shell_lamp': 'lamp',
              'd_aquarium': 'crystal', 'd_crystal_ball': 'magic', 'd_candelabra': 'candle', 'd_orrery': 'candle', 'd_pipe_lamp': 'lamp',
              'd_automaton': 'magic', 'd_gilt_candelabrum': 'candle', 'd_neon_sign': 'magic', 'd_jukebox': 'lamp', 'd_candle_cluster': 'candle',
              'd_fir_tree': 'candle', 'd_garland': 'candle'}


def views(name):
    """Every view of a piece: {key: (picture, tiles across, tiles deep, pad, light fields)}. A wall piece has one view (its empty floor
    trimmed: the game lifts it by pad), a rug two, the rest four. The light sits at the middle of what glows in each view."""
    v, spot = D[name]
    turns = (0,) if spot == 'wall' else ((0, 1) if spot == 'rug' else (0, 1, 2, 3))
    out = {}
    for k in turns:
        t = v.turned(k); info = {}; im = t.render(shadow=spot == 'floor', info=info); pad = 0
        if spot == 'wall':
            a = np.array(im)[:, :, 3]; rows = np.nonzero(a.any(axis=1))[0]; pad = im.height - 1 - int(rows[-1]); im = im.crop((0, 0, im.width, im.height - pad))
        lt_ = {}
        if name in LIGHT_KIND and 'glow' in info:
            gx, gy, n = info['glow']; lt_ = {'light': LIGHT_KIND[name], 'lx': int(round(gx)), 'ly': int(round(gy - info['top']))}
        out[f'{name}_{k}'] = (im, t.tw, t.th, pad, lt_)
    return out


def pack(only=None):
    imgs = {}
    for name in D:
        if only and name not in only: continue
        imgs.update(views(name))
    return imgs


def sheet_of(only=None, sc=3):
    names = [n for n in D if not only or n in only]; items = []
    for n in names:
        vs = views(n)
        for k in sorted(vs): items.append((k, vs[k][0]))
    look(items, os.path.join(PREVIEW, 'cityin_decor.png'), scale=sc, cols=8); print(len(names), 'pieces')


def write():
    imgs = pack(); names = sorted(imgs, key=lambda n: (-imgs[n][0].height, n)); W = 1024; x = y = rowh = 0; meta = {}
    for n in names:
        im, tw, th, pad, lt_ = imgs[n]
        if x + im.width > W: x = 0; y += rowh; rowh = 0
        meta[n] = dict(x=x, y=y, w=im.width, h=im.height, tw=tw, th=th); x += im.width; rowh = max(rowh, im.height)
        if pad: meta[n]['pad'] = pad
        meta[n].update(lt_)
    old = load_json('data/decor_atlas.json'); gone = [k for k in old if k not in meta]
    assert not gone, 'decor keys no longer drawn: %s' % gone[:5]
    atlas = Image.new('RGBA', (W, y + rowh), (0, 0, 0, 0))
    for n in names: atlas.paste(imgs[n][0], (meta[n]['x'], meta[n]['y']))
    atlas.save(P('assets/buildings/decor.png')); json.dump(meta, open(P('data/decor_atlas.json'), 'w'))
    print(len(D), 'pieces,', len(names), 'views,', atlas.size, sum(1 for m in meta.values() if 'light' in m), 'views with a light')


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'sheet':
        sheet_of(sys.argv[2:] or None); sys.exit()
    write()
