"""0.93.0: room finishes, the walls and floors you can choose for each room of the shop (src/shop_room.gd draws them).
Walls are strips 16 px wide and 42 px tall that repeat along a back wall (the back wall stands 42 px, with two rows a wall piece can hang
in: eye level and high). Floors are 32 px squares that repeat both ways, drawn over the boards of a room (a carpet or tiles you laid on
top stay on top). Everything is painted straight from the palette's ramps, lit from above like the rest of the rooms.
Writes assets/interior/finish.png and data/finish.json ({"walls": {name: [x, y]}, "floors": {name: [x, y]}}).
Run from art_src:  python3 art93_finish.py   (a 4x preview goes to PREVIEW/finish.png)
"""
import os, json
import numpy as np
from art92_cityin_vox import RAMPS, P, PREVIEW, Image

H = 42


def ramp(n): return [tuple(c) for c in RAMPS[n]]


def strip(w, h): return np.zeros((h, w, 4), np.uint8)


def fill(a, x0, y0, x1, y1, c):
    a[y0:y1, x0:x1, :3] = c[:3]; a[y0:y1, x0:x1, 3] = 255


def dot(a, x, y, c): fill(a, x, y, x + 1, y + 1, c)


def toimg(a): return Image.fromarray(a, 'RGBA')


def mix(c1, c2, t): return tuple(int(round(c1[i] * (1 - t) + c2[i] * t)) for i in range(3)) + (255,)


# 0.95.0: how far each floor's pattern is drawn back toward its own average colour, so a floor reads as one surface under the pieces
# on it, not as a pattern that pulls the eye. Carpets and boards were already quiet; tiles and checks get the most.
CALM = {'oak': 0.35, 'walnut': 0.3, 'parquet': 0.25, 'checker': 0.35, 'flag': 0.4, 'terra': 0.45, 'blue_tile': 0.45, 'slate': 0.35,
        'green_carpet': 0.45, 'violet_carpet': 0.45}


def calm(a, k):
    rgb = a[:, :, :3].astype(np.float32); m = a[:, :, 3] > 0
    mean = rgb[m].mean(axis=0); out = rgb * (1 - k) + mean * k
    a[:, :, :3] = np.clip(np.round(out), 0, 255).astype(np.uint8); return a


def skirting(a, wd, y=39):
    fill(a, 0, y, 16, y + 1, wd[3]); fill(a, 0, y + 1, 16, y + 2, wd[1]); fill(a, 0, y + 2, 16, H, wd[0])


def cornice(a, wd):
    fill(a, 0, 0, 16, 1, wd[3]); fill(a, 0, 1, 16, 3, wd[2]); fill(a, 0, 3, 16, 4, wd[1])


def wainscot(a, wd, oak, top=25):
    """An oak chair rail at `top`, and under it a wainscot of one sunk panel to each strip."""
    fill(a, 0, top, 16, top + 1, oak[4]); fill(a, 0, top + 1, 16, top + 2, oak[3]); fill(a, 0, top + 2, 16, top + 3, oak[1])
    fill(a, 0, top + 3, 16, 39, wd[2])
    y0, y1 = top + 5, 37
    fill(a, 3, y0, 14, y1, wd[2]); fill(a, 3, y0, 14, y0 + 1, wd[1]); fill(a, 3, y0, 4, y1, wd[1])
    fill(a, 4, y1 - 1, 14, y1, wd[3]); fill(a, 13, y0 + 1, 14, y1, wd[3])


WALLS = {}


def wall(name):
    def deco(fn): WALLS[name] = fn; return fn
    return deco


@wall('wainscot')
def _():
    """The shop floor's own: warm cream plaster over a walnut wainscot (the wall it always had)."""
    a = strip(16, H); wd = ramp('wood_dark'); pl = ramp('fur_cream'); oak = ramp('wood')
    cornice(a, wd); fill(a, 0, 4, 16, 6, pl[1]); fill(a, 0, 6, 16, 25, pl[2]); wainscot(a, wd, oak); skirting(a, wd)
    return a


@wall('brick')
def _():
    """The back room's: brick in a warm clay red, a dark beam along the top carrying a pipe, and a timber skirting."""
    a = strip(16, H); br = ramp('clay'); wd = ramp('wood_dark'); ir = ramp('iron')
    cornice(a, wd)
    fill(a, 0, 4, 16, 5, ir[4]); fill(a, 0, 5, 16, 6, ir[3]); fill(a, 0, 6, 16, 7, ir[1])
    fill(a, 0, 7, 16, 39, br[3])
    for k, y in enumerate(range(7, 39, 6)):
        if y + 5 < 39: fill(a, 0, y + 5, 16, y + 6, br[2])
        off = 0 if k % 2 == 0 else 8
        for x in (off + 7, (off + 15) % 16): fill(a, x, y, x + 1, min(39, y + 5), br[2])
        if k % 3 == 1: fill(a, (off + 2) % 16, y, (off + 6) % 16 or 16, y + 1, br[4])
    skirting(a, wd)
    return a


@wall('boards')
def _():
    """The loft's: upright boards under a roof beam, two to a strip with a dark joint."""
    a = strip(16, H); wd = ramp('wood'); bd = ramp('wood_dark')
    fill(a, 0, 0, 16, 1, bd[3]); fill(a, 0, 1, 16, 4, bd[2]); fill(a, 0, 4, 16, 5, bd[1])
    fill(a, 0, 5, 16, 39, wd[2]); fill(a, 8, 5, 16, 39, wd[3])
    for x in (7, 15): fill(a, x, 5, x + 1, 39, wd[1])
    fill(a, 0, 5, 16, 6, wd[1]); dot(a, 3, 14, wd[1]); dot(a, 11, 29, wd[2])
    fill(a, 0, 39, 16, 40, bd[3]); fill(a, 0, 40, 16, H, bd[1])
    return a


@wall('dado')
def _():
    """Upstairs: pale plaster over a painted teal dado and a simple skirting."""
    a = strip(16, H); pl = ramp('cloth_white'); wd = ramp('wood'); dd = ramp('cloth_teal')
    cornice(a, wd); fill(a, 0, 4, 16, 5, pl[1]); fill(a, 0, 5, 16, 28, pl[2])
    fill(a, 0, 28, 16, 29, wd[3]); fill(a, 0, 29, 16, 30, wd[1])
    fill(a, 0, 30, 16, 39, dd[2]); fill(a, 0, 30, 16, 31, dd[1])
    skirting(a, wd)
    return a


@wall('stripe')
def _():
    """Sage and cream striped paper over an oak rail and a walnut wainscot."""
    a = strip(16, H); wd = ramp('wood_dark'); oak = ramp('wood'); cr = ramp('fur_cream'); sg = ramp('leaf_dark')
    cornice(a, wd); fill(a, 0, 4, 16, 25, cr[2])
    for x in (2, 10): fill(a, x, 4, x + 4, 25, sg[5]); fill(a, x, 4, x + 1, 25, sg[4])
    fill(a, 0, 4, 16, 6, cr[1]); wainscot(a, wd, oak); skirting(a, wd)
    return a


@wall('damask')
def _():
    """Deep red paper with a gold figure, over a walnut wainscot: for a grand room."""
    a = strip(16, H); wd = ramp('wood_dark'); oak = ramp('wood'); rd = ramp('cloth_red'); gd = ramp('gold')
    cornice(a, wd); fill(a, 0, 4, 16, 25, rd[1]); fill(a, 0, 4, 16, 6, rd[0])
    for cx, cy in ((4, 10), (12, 20)):
        dot(a, cx, cy - 2, gd[2]); fill(a, cx - 1, cy - 1, cx + 2, cy, gd[2]); fill(a, cx - 2, cy, cx + 3, cy + 1, gd[3]); fill(a, cx - 1, cy + 1, cx + 2, cy + 2, gd[2]); dot(a, cx, cy + 2, gd[2])
        dot(a, cx, cy, rd[1])
    wainscot(a, wd, oak); skirting(a, wd)
    return a


@wall('stone')
def _():
    """Dressed stone in big blocks, like a keep's hall."""
    a = strip(16, H); st = ramp('stone_warm'); wd = ramp('wood_dark')
    fill(a, 0, 0, 16, 39, st[3])
    for k, y in enumerate(range(0, 39, 10)):
        fill(a, 0, y, 16, y + 1, st[1]); fill(a, 0, y + 1, 16, y + 2, st[4])
        x = 4 if k % 2 == 0 else 12; fill(a, x, y, x + 1, min(39, y + 10), st[1]); fill(a, x + 1, y + 1, x + 2, min(39, y + 10), st[4])
    dot(a, 9, 15, st[2]); dot(a, 2, 27, st[2]); dot(a, 13, 34, st[2])
    fill(a, 0, 39, 16, 40, st[1]); fill(a, 0, 40, 16, H, wd[0])
    return a


@wall('navy')
def _():
    """Navy panelling with a brass rail: a smart, dark room."""
    a = strip(16, H); nv = ramp('cloth_navy'); br = ramp('brass'); wd = ramp('wood_dark')
    cornice(a, wd); fill(a, 0, 4, 16, 39, nv[1]); fill(a, 0, 4, 16, 5, nv[0])
    fill(a, 2, 7, 14, 22, nv[1]); fill(a, 2, 7, 14, 8, nv[0]); fill(a, 2, 7, 3, 22, nv[0]); fill(a, 3, 21, 14, 22, nv[2]); fill(a, 13, 8, 14, 22, nv[2])
    fill(a, 0, 25, 16, 26, br[4]); fill(a, 0, 26, 16, 27, br[2])
    fill(a, 2, 29, 14, 37, nv[1]); fill(a, 2, 29, 14, 30, nv[0]); fill(a, 2, 29, 3, 37, nv[0]); fill(a, 3, 36, 14, 37, nv[2]); fill(a, 13, 30, 14, 37, nv[2])
    skirting(a, wd)
    return a


@wall('tile')
def _():
    """White tiles over a blue band: clean, a workshop's wall."""
    a = strip(16, H); wh = ramp('salt'); bl = ramp('petal_blue'); wd = ramp('wood_dark')
    fill(a, 0, 0, 16, 39, wh[2])
    for k, y in enumerate(range(0, 39, 5)):
        fill(a, 0, y, 16, y + 1, wh[1])
        for x in ((3, 11) if k % 2 == 0 else (7, 15)): fill(a, x, y, x + 1, y + 5, wh[1])
        fill(a, 0, y + 1, 16, y + 2, wh[3])
    fill(a, 0, 30, 16, 34, bl[1]); fill(a, 0, 30, 16, 31, bl[2]); fill(a, 0, 33, 16, 34, bl[0])
    fill(a, 0, 39, 16, 40, wh[0]); fill(a, 0, 40, 16, H, wd[0])
    return a


@wall('starry')
def _():
    """Deep violet paper scattered with little stars: for a room full of old books."""
    a = strip(16, H); vi = ramp('adamant'); gd = ramp('gold'); wd = ramp('wood_dark'); oak = ramp('wood')
    cornice(a, wd); fill(a, 0, 4, 16, 25, vi[1]); fill(a, 0, 4, 16, 6, vi[0])
    for x, y in ((3, 9), (11, 15), (6, 20), (13, 7)):
        dot(a, x, y, gd[4]); dot(a, x - 1, y, gd[2]); dot(a, x + 1, y, gd[2]); dot(a, x, y - 1, gd[2]); dot(a, x, y + 1, gd[2])
    dot(a, 8, 12, vi[3]); dot(a, 1, 18, vi[3])
    wainscot(a, wd, oak); skirting(a, wd)
    return a


@wall('leafy')
def _():
    """Forest green paper with pale sprigs, over an oak wainscot."""
    a = strip(16, H); gr = ramp('leaf_dark'); lf = ramp('leaf'); wd = ramp('wood_dark'); oak = ramp('wood')
    cornice(a, wd); fill(a, 0, 4, 16, 25, gr[2]); fill(a, 0, 4, 16, 6, gr[1])
    for cx, cy in ((4, 11), (12, 19)):
        fill(a, cx, cy - 3, cx + 1, cy + 3, lf[4]); dot(a, cx - 1, cy - 1, lf[5]); dot(a, cx + 1, cy, lf[5]); dot(a, cx - 1, cy + 1, lf[5]); dot(a, cx + 1, cy - 2, lf[5])
    wainscot(a, wd, oak); skirting(a, wd)
    return a


FLOORS = {}


def floor(name):
    def deco(fn): FLOORS[name] = fn; return fn
    return deco


def boards(a, wd, step=4):
    """Boards running across, staggered joints, one row of grain to a board."""
    for k, y in enumerate(range(0, 32, step)):
        fill(a, 0, y, 32, y + step, wd[2 + (k % 2)]); fill(a, 0, y + step - 1, 32, y + step, wd[0])
        j = (k * 11) % 32; fill(a, j, y, j + 1, y + step - 1, wd[0])
        j2 = (j + 17) % 32; fill(a, j2, y, j2 + 1, y + step - 1, wd[0])
        fill(a, (j + 5) % 32, y + 1, (j + 5) % 32 + 3, y + 2, wd[1 + (k % 2)])


@floor('oak')
def _():
    """Light oak boards."""
    a = strip(32, 32); boards(a, ramp('wood_light')); return a


@floor('walnut')
def _():
    """Dark walnut boards."""
    a = strip(32, 32); w = ramp('wood_dark'); boards(a, [w[0], w[1], w[2], w[3], w[4]]); return a


@floor('parquet')
def _():
    """Basket-weave parquet (0.95.0: calmer): squares of four wide slats, laid one way then the other, in two close shades of one wood,
    with fine seams a shade darker. Big enough and quiet enough to sit under a shop full of pieces without pulling the eye."""
    a = strip(32, 32); w = ramp('wood'); seam = mix(w[2], w[1], 0.55); lo = w[2]; hi = mix(w[2], w[3], 0.35)
    for ty in range(2):
        for tx in range(2):
            x, y = tx * 16, ty * 16; across = (tx + ty) % 2 == 0
            for k in range(4):
                c = hi if k % 2 == 0 else lo
                if across: fill(a, x, y + k * 4, x + 16, y + k * 4 + 4, c); fill(a, x, y + k * 4 + 3, x + 16, y + k * 4 + 4, mix(c, seam, 0.6))
                else: fill(a, x + k * 4, y, x + k * 4 + 4, y + 16, c); fill(a, x + k * 4 + 3, y, x + k * 4 + 4, y + 16, mix(c, seam, 0.6))
            fill(a, x, y, x + 16, y + 1, seam); fill(a, x, y, x + 1, y + 16, seam)
    dot(a, 6, 2, hi); dot(a, 21, 9, lo); dot(a, 10, 26, hi)
    return a


@floor('checker')
def _():
    """Black and cream checks, polished."""
    a = strip(32, 32); m = ramp('marble'); c = ramp('coal')
    for ty in range(4):
        for tx in range(4):
            col = m if (tx + ty) % 2 == 0 else c
            fill(a, tx * 8, ty * 8, tx * 8 + 8, ty * 8 + 8, col[2]); fill(a, tx * 8, ty * 8, tx * 8 + 8, ty * 8 + 1, col[3])
            dot(a, tx * 8 + 2, ty * 8 + 2, col[4])
    return a


@floor('flag')
def _():
    """Flagstones of different sizes."""
    a = strip(32, 32); s = ramp('stone_warm')
    fill(a, 0, 0, 32, 32, s[3])
    for r in ((0, 0, 14, 12), (14, 0, 32, 8), (14, 8, 24, 18), (24, 8, 32, 18), (0, 12, 14, 24), (14, 18, 32, 32), (0, 24, 14, 32)):
        x0, y0, x1, y1 = r
        fill(a, x0, y0, x1, y0 + 1, s[1]); fill(a, x0, y0, x0 + 1, y1, s[1]); fill(a, x0 + 1, y0 + 1, x1, y0 + 2, s[4])
    fill(a, 17, 21, 21, 22, s[2]); dot(a, 5, 5, s[2]); fill(a, 26, 11, 28, 12, s[4])
    return a


@floor('terra')
def _():
    """Terracotta tiles with pale grout."""
    a = strip(32, 32); c = ramp('clay'); s = ramp('sandstone')
    fill(a, 0, 0, 32, 32, s[4])
    for ty in range(4):
        for tx in range(4):
            x, y = tx * 8, ty * 8; fill(a, x + 1, y + 1, x + 8, y + 8, c[2 + (tx * 3 + ty) % 2]); fill(a, x + 1, y + 1, x + 8, y + 2, c[4])
    return a


@floor('blue_tile')
def _():
    """Blue and white tiles, a star in each."""
    a = strip(32, 32); w = ramp('salt'); b = ramp('petal_blue')
    for ty in range(2):
        for tx in range(2):
            x, y = tx * 16, ty * 16
            fill(a, x, y, x + 16, y + 16, w[2]); fill(a, x, y, x + 16, y + 1, w[1]); fill(a, x, y, x + 1, y + 16, w[1])
            fill(a, x + 7, y + 3, x + 9, y + 13, b[1]); fill(a, x + 3, y + 7, x + 13, y + 9, b[1]); fill(a, x + 6, y + 6, x + 10, y + 10, b[2])
            for cx, cy in ((x + 2, y + 2), (x + 13, y + 2), (x + 2, y + 13), (x + 13, y + 13)): dot(a, cx, cy, b[2])
    return a


@floor('slate')
def _():
    """Dark slate squares."""
    a = strip(32, 32); s = ramp('slate')
    for ty in range(2):
        for tx in range(2):
            x, y = tx * 16, ty * 16; fill(a, x, y, x + 16, y + 16, s[2 + (tx + ty) % 2]); fill(a, x, y, x + 16, y + 1, s[0]); fill(a, x, y, x + 1, y + 16, s[0])
            fill(a, x + 1, y + 1, x + 16, y + 2, s[4]); dot(a, x + 9, y + 10, s[1])
    return a


@floor('green_carpet')
def _():
    """A green carpet with a small gold figure."""
    a = strip(32, 32); g = ramp('leaf_dark'); gd = ramp('gold')
    fill(a, 0, 0, 32, 32, g[2])
    for y in range(0, 32, 2):
        for x in range((y // 2) % 2, 32, 2): dot(a, x, y, g[3])
    for cx, cy in ((8, 8), (24, 24)):
        dot(a, cx, cy - 1, gd[2]); dot(a, cx - 1, cy, gd[2]); dot(a, cx + 1, cy, gd[2]); dot(a, cx, cy + 1, gd[2]); dot(a, cx, cy, gd[3])
    for cx, cy in ((24, 8), (8, 24)): dot(a, cx, cy, g[4])
    return a


@floor('violet_carpet')
def _():
    """A violet carpet with little stars."""
    a = strip(32, 32); v = ramp('adamant'); gd = ramp('gold')
    fill(a, 0, 0, 32, 32, v[1])
    for y in range(0, 32, 2):
        for x in range((y // 2) % 2, 32, 2): dot(a, x, y, v[2])
    for cx, cy in ((6, 7), (22, 13), (13, 25), (28, 28)): dot(a, cx, cy, gd[4]); dot(a, cx - 1, cy, gd[2]); dot(a, cx + 1, cy, gd[2])
    return a


def main():
    items = [('w_' + n, toimg(fn())) for n, fn in WALLS.items()] + [('f_' + n, toimg(calm(fn(), CALM.get(n, 0.35)))) for n, fn in FLOORS.items()]
    W = 512; x = y = rowh = 0; meta = {'walls': {}, 'floors': {}}
    for n, im in items:
        if x + im.width > W: x = 0; y += rowh; rowh = 0
        meta['walls' if n.startswith('w_') else 'floors'][n[2:]] = [x, y]; x += im.width; rowh = max(rowh, im.height)
    atlas = Image.new('RGBA', (W, y + rowh), (0, 0, 0, 0))
    for n, im in items:
        k = 'walls' if n.startswith('w_') else 'floors'; atlas.paste(im, tuple(meta[k][n[2:]]))
    atlas.save(P('assets/interior/finish.png')); json.dump(meta, open(P('data/finish.json'), 'w'))
    # preview: each wall six strips wide, each floor three squares wide, at 4x
    tiles = []
    for n, fn in WALLS.items():
        im = toimg(fn()); row = Image.new('RGBA', (96, H)); [row.paste(im, (i * 16, 0)) for i in range(6)]; tiles.append(row)
    for n, fn in FLOORS.items():
        im = toimg(calm(fn(), CALM.get(n, 0.35))); sq = Image.new('RGBA', (96, 64)); [sq.paste(im, (i * 32, j * 32)) for i in range(3) for j in range(2)]; tiles.append(sq)
    pv = Image.new('RGBA', (6 * 100, ((len(tiles) + 5) // 6) * 70), (40, 34, 48, 255))
    for i, t in enumerate(tiles): pv.paste(t, ((i % 6) * 100, (i // 6) * 70))
    os.makedirs(PREVIEW, exist_ok=True); pv.resize((pv.width * 3, pv.height * 3), Image.NEAREST).save(os.path.join(PREVIEW, 'finish.png'))
    print(len(WALLS), 'walls,', len(FLOORS), 'floors', atlas.size)


if __name__ == '__main__':
    main()
