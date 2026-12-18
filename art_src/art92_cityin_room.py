"""0.92.0 (cityin): the rooms themselves, as pieces the game lays along their walls (src/shop_room.gd): the wall faces of the shop floor,
the back room, the loft and the rooms upstairs (strips 16 px wide that repeat along a wall), and everything built into or hung on them:
pilasters, glass cases of boxed cards, framed cards, wall lamps lit and unlit, windows by day and by night, the staff doorway, the stairs
up, the stock hatch, the Finished Cards bin, the loft stair, beds and chests, bedroom doors and the stairwell, and the small things that
make a room look lived in (a broom, stacked card boxes, a cat asleep on a chair, posters, a shelf of jars, a plant on a sill...).
Strips are painted straight from palette ramps; pieces are small solid models drawn with the fixtures' renderer (art92_cityin_vox.py),
so they share the fixtures' light, outlines and palette. Writes assets/interior/room.png and data/room.json ({name: [x, y, w, h, ref]}: ref is the row where the model's floor line
at its back plane lands, so a piece is set on a wall or a tile by that row; a strip's ref is 0).
Run from art_src:  python3 art92_cityin_room.py   (a 4x sheet goes to PREVIEW/cityin_room.png)
"""
import os, json, random
import numpy as np
from art92_cityin_vox import Vox, M, mid, shade, look, PAL, RAMPS, report, report_line, P, PREVIEW, Image, outline, sheet

OUT = {}                                       # name -> picture


def ramp(n): return [tuple(c) for c in RAMPS[n]]


def strip(w, h): return np.zeros((h, w, 4), np.uint8)


def fill(a, x0, y0, x1, y1, c):
    a[y0:y1, x0:x1, :3] = c[:3]; a[y0:y1, x0:x1, 3] = 255


def toimg(a): return Image.fromarray(a, 'RGBA')


# ==================================================================== wall faces: 16 px strips that repeat along a wall
def w_shop():
    """The shop floor's back wall, 42 px: a moulded walnut cornice, warm cream plaster, an oak chair rail, a walnut wainscot of one sunk
    panel to each strip, and a dark skirting where it meets the boards. Light from above: the cornice's top catches it, its foot throws
    a line of shade on the plaster."""
    a = strip(16, 42); wd = ramp('wood_dark'); pl = ramp('fur_cream'); oak = ramp('wood')
    fill(a, 0, 0, 16, 1, wd[3]); fill(a, 0, 1, 16, 3, wd[2]); fill(a, 0, 3, 16, 4, wd[1])            # the cornice
    fill(a, 0, 4, 16, 6, pl[1]); fill(a, 0, 6, 16, 25, pl[2])                                          # its shade, then the plaster
    fill(a, 0, 25, 16, 26, oak[4]); fill(a, 0, 26, 16, 27, oak[3]); fill(a, 0, 27, 16, 28, oak[1])     # the chair rail
    fill(a, 0, 28, 16, 39, wd[2])                                                                       # the wainscot: a frame...
    fill(a, 3, 30, 14, 37, wd[2]); fill(a, 3, 30, 14, 31, wd[1]); fill(a, 3, 30, 4, 37, wd[1])        # ...and its sunk panel: shade at the top and left,
    fill(a, 4, 36, 14, 37, wd[3]); fill(a, 13, 31, 14, 37, wd[3])                                      # light along the foot and right
    fill(a, 0, 39, 16, 40, wd[3]); fill(a, 0, 40, 16, 41, wd[1]); fill(a, 0, 41, 16, 42, wd[0])      # the skirting
    return toimg(a)


def w_back():
    """The back room's far wall, 34 px: plain brick in a warm clay red, a dark beam along the top carrying a pipe, and a timber skirting."""
    a = strip(16, 34); br = ramp('clay'); wd = ramp('wood_dark'); ir = ramp('iron')
    fill(a, 0, 0, 16, 1, wd[3]); fill(a, 0, 1, 16, 3, wd[2]); fill(a, 0, 3, 16, 4, wd[1])            # the beam
    fill(a, 0, 4, 16, 5, ir[4]); fill(a, 0, 5, 16, 6, ir[3]); fill(a, 0, 6, 16, 7, ir[1])            # the pipe along it, lit along its top
    fill(a, 0, 7, 16, 30, br[3])
    for k, y in enumerate(range(7, 30, 6)):                                                            # courses: 5 px of brick, a mortar line a step down
        if y + 5 < 30: fill(a, 0, y + 5, 16, y + 6, br[2])
        off = 0 if k % 2 == 0 else 8
        for x in (off + 7, (off + 15) % 16): fill(a, x, y, x + 1, min(30, y + 5), br[2])
        if k % 3 == 1: fill(a, (off + 2) % 16, y, (off + 6) % 16 or 16, y + 1, br[4])                  # a lighter brick face here and there, lit on its top edge
    fill(a, 0, 30, 16, 31, wd[3]); fill(a, 0, 31, 16, 33, wd[2]); fill(a, 0, 33, 16, 34, wd[0])      # the skirting
    return toimg(a)


def w_plain():
    """Upstairs: pale plaster over a painted dado rail and a simple skirting, 34 px."""
    a = strip(16, 34); pl = ramp('cloth_white'); wd = ramp('wood'); dd = ramp('cloth_teal')
    fill(a, 0, 0, 16, 1, wd[3]); fill(a, 0, 1, 16, 3, wd[2]); fill(a, 0, 3, 16, 4, wd[1])
    fill(a, 0, 4, 16, 5, pl[1]); fill(a, 0, 5, 16, 22, pl[2])
    fill(a, 0, 22, 16, 23, wd[3]); fill(a, 0, 23, 16, 24, wd[1])                                       # the dado rail
    fill(a, 0, 24, 16, 31, dd[2]); fill(a, 0, 24, 16, 25, dd[1])                                       # a painted dado below it
    fill(a, 0, 31, 16, 32, wd[3]); fill(a, 0, 32, 16, 33, wd[2]); fill(a, 0, 33, 16, 34, wd[0])
    return toimg(a)


def w_loft():
    """The loft: upright boards under the roof beam, 34 px, two boards to a strip with a dark joint, a beam above and below."""
    a = strip(16, 34); wd = ramp('wood'); bd = ramp('wood_dark')
    fill(a, 0, 0, 16, 1, bd[3]); fill(a, 0, 1, 16, 4, bd[2]); fill(a, 0, 4, 16, 5, bd[1])
    fill(a, 0, 5, 16, 31, wd[2]); fill(a, 8, 5, 16, 31, wd[3])
    for x in (7, 15): fill(a, x, 5, x + 1, 31, wd[1])
    fill(a, 0, 5, 16, 6, wd[1])
    fill(a, 0, 31, 16, 32, bd[3]); fill(a, 0, 32, 16, 34, bd[1])
    return toimg(a)


def w_top():
    """The top of a wall seen from above (16 x 16, repeats both ways): dressed stone, lit, in big quiet blocks."""
    a = strip(16, 16); st = ramp('stone_warm')
    fill(a, 0, 0, 16, 16, st[3]); fill(a, 0, 7, 16, 8, st[2]); fill(a, 0, 15, 16, 16, st[2]); fill(a, 7, 0, 8, 8, st[2]); fill(a, 15, 8, 16, 16, st[2])
    return toimg(a)


# ==================================================================== pieces: small models, drawn from the front
REF = {}                                       # name -> the picture's row where the model's floor meets its back plane (x 0, y 0, z 0)


def render(v, shadow=False):
    """The front view, cropped top and bottom; REF keeps where the model's floor line at its back (y 0, z 0) lands in the picture."""
    info = {}; im = v.turned(0).render(shadow=shadow, info=info); ref = v.H + 1 - info['top']
    a = np.array(im); rows = np.nonzero(a[:, :, 3].any(axis=1))[0]
    return im.crop((0, 0, im.width, int(rows[-1]) + 1)), ref


def piece(name, tw=1, th=1, h=48, shadow=False):
    def deco(fn):
        v = Vox(tw, th, h); fn(v); OUT[name], REF[name] = render(v, shadow); return fn
    return deco


WD, OAK, PINE, IRON, BRASS, PAPER, GLASS = ('wood_dark', 2), ('wood', 3), ('wood_light', 2), ('iron', 3), ('brass', 4), ('ui_paper', 4), ('ice', 3)
BOXES = [('cloth_red', 2), ('cloth_blue', 3), ('cloth_yellow', 3), ('cloth_green', 3), ('cloth_purple', 3), ('cloth_orange', 3)]


@piece('pilaster', 1, 1, 44)
def _(v):
    """A walnut pilaster standing proud of the wall: a plinth, a fluted shaft and a capital."""
    v.box(5, 0, 0, 11, 3, 4, WD); v.box(6, 0, 4, 10, 2, 38, ('wood_dark', 3)); v.box(5, 0, 38, 11, 3, 42, WD)
    v.box(7, 1, 6, 8, 2, 36, ('wood_dark', 2)); v.box(8, 1, 6, 9, 2, 36, ('wood_dark', 4))


@piece('case', 2, 1, 26)
def _(v):
    """A shallow walnut case on the wall with two glass-fronted shelves of boxed cards."""
    v.box(1, 0, 0, 31, 4, 22, WD); v.cut(2, 2, 1, 30, 4, 10); v.cut(2, 2, 11, 30, 4, 21)
    v.box(2, 1, 1, 30, 2, 21, ('wood_dark', 1))
    r = random.Random(4)
    for z0 in (1, 11):
        x = 3
        while x < 28:
            w = r.choice((3, 3, 4)); hh = r.choice((6, 7, 8)); c = BOXES[r.randrange(len(BOXES))]
            if x + w > 29: break
            v.box(x, 2, z0, x + w, 4, z0 + hh, c); x += w + (1 if r.random() < 0.4 else 0)
    v.box(1, 3, 10, 31, 4, 11, WD)


def frame_piece(name, art):
    @piece(name, 1, 1, 22)
    def _(v):
        """A framed card: a gilt frame, a cream mount and the card's picture."""
        v.box(1, 0, 0, 15, 2, 20, ('gold', 3)); v.box(3, 1, 2, 13, 2, 18, PAPER, flat=True)
        v.box(4, 1, 9, 12, 2, 16, art, flat=True); v.box(4, 1, 5, 12, 2, 6, ('ui_paper', 2), flat=True); v.box(4, 1, 3, 9, 2, 4, ('ui_paper', 2), flat=True)


for _i, _c in enumerate((('rarity_rare', 2), ('berry', 3), ('rarity_uncommon', 2), ('rarity_mythic', 2))): frame_piece('frame%d' % _i, _c)


def sconce_piece(name, lit):
    @piece(name, 1, 1, 18)
    def _(v):
        """A brass wall lamp: a bracket, a glass shade and the flame (lit at night)."""
        v.box(7, 0, 2, 9, 3, 4, BRASS); v.box(7, 2, 4, 9, 4, 6, BRASS)
        v.cyl(8, 3, 2.6, 6, 13, ('light_warm', 2) if lit else ('ice', 4), glow=lit); v.cyl(8, 3, 3.0, 13, 15, BRASS); v.cyl(8, 3, 1.4, 5, 6, BRASS)
        if lit: v.box(7, 3, 8, 9, 5, 11, ('fire', 5), glow=True)


sconce_piece('sconce', False); sconce_piece('sconce_lit', True)


def window_piece(name, night, w=1, curtain=None):
    @piece(name, w, 1, 20)
    def _(v):
        """A window in the wall: a sill, a painted frame, glass with the sky behind it (day) or the night with a star in it, and curtains."""
        W = 16 * w; x0, x1 = 2, W - 2
        v.box(x0 - 1, 0, 0, x1 + 1, 3, 2, ('wood', 4)); v.box(x0, 0, 2, x1, 2, 16, ('wood', 3))
        sky = ('crystal_blue', 3) if not night else ('cloth_navy', 2)
        v.box(x0 + 1, 1, 3, x1 - 1, 2, 15, sky, flat=True)
        if not night: v.box(x0 + 2, 1, 11, x0 + 6, 2, 13, ('crystal_blue', 4), flat=True)               # a light cloud
        else: v.box(x1 - 5, 1, 11, x1 - 4, 2, 12, ('light_warm', 2), glow=True)                          # a star
        v.box((x0 + x1) // 2, 1, 3, (x0 + x1) // 2 + 1, 2, 15, ('wood', 3)); v.box(x0 + 1, 1, 8, x1 - 1, 2, 9, ('wood', 3))
        if curtain:
            v.box(x0 - 2, 2, 3, x0 + 2, 4, 17, curtain); v.box(x1 - 2, 2, 3, x1 + 2, 4, 17, curtain); v.box(x0 - 3, 2, 17, x1 + 3, 3, 18, ('wood_dark', 2))


window_piece('win_high', False); window_piece('win_high_n', True)
CURTAIN = [('cloth_red', 2), ('cloth_blue', 2), ('cloth_green', 2), ('cloth_purple', 2)]
for _i, _c in enumerate(CURTAIN): window_piece('win_bed%d' % _i, False, 2, _c); window_piece('win_bed%d_n' % _i, True, 2, _c)


@piece('pegs', 2, 1, 14)
def _(v):
    """Tools on a peg rail: a saw, a mallet, a square, a coil of twine."""
    v.box(2, 0, 10, 30, 2, 12, WD)
    v.box(4, 1, 3, 11, 2, 9, ('steel', 4)); v.box(11, 1, 6, 13, 2, 10, OAK)
    v.box(15, 1, 2, 18, 2, 5, ('wood', 2)); v.box(16, 1, 5, 17, 2, 10, OAK)
    v.box(20, 1, 3, 21, 2, 10, ('iron', 4)); v.box(20, 1, 3, 24, 2, 4, ('iron', 4))
    v.cyl(27.5, 1.5, 2.2, 4, 9, ('straw', 2))


@piece('door_staff', 3, 1, 46)
def _(v):
    """The staff doorway: an oak casing round a dark opening, the back room's boards seen through it."""
    v.box(1, 0, 0, 7, 4, 44, OAK); v.box(41, 0, 0, 47, 4, 44, OAK); v.box(1, 0, 38, 47, 4, 44, OAK)
    v.box(7, 1, 0, 41, 2, 38, ('ui_walnut', 1)); v.box(7, 2, 0, 41, 4, 1, ('bark', 3))
    v.box(7, 1, 0, 41, 2, 6, ('stone_warm', 2))                                                          # the back room's flagstones, seen through it
    v.box(2, 3, 2, 6, 4, 36, ('wood', 4)); v.box(42, 3, 2, 46, 4, 36, ('wood', 2)); v.box(2, 3, 39, 46, 4, 43, ('wood', 4))


@piece('stair_up', 3, 1, 46)
def _(v):
    """The stairs up to your rooms: an oak casing, the treads rising into the wall, warm light from the landing at the top."""
    v.box(1, 0, 0, 7, 4, 44, OAK); v.box(41, 0, 0, 47, 4, 44, OAK); v.box(1, 0, 38, 47, 4, 44, OAK)
    v.box(7, 0, 0, 41, 1, 38, ('ink', 2))
    for k in range(9):
        z = k * 4; y = 3 - min(3, k // 3)
        v.box(7, 0, z, 41, 1 + max(0, 3 - k), z + 4, ('bark', 4) if k % 2 == 0 else ('bark', 3))
    v.box(7, 0, 33, 41, 1, 38, ('light_warm', 0), glow=True)
    v.box(2, 3, 2, 6, 4, 36, ('wood', 4)); v.box(42, 3, 2, 46, 4, 36, ('wood', 2))


@piece('hatch', 3, 1, 46)
def _(v):
    """The stock hatch: a recess in the wall with two shelves of the shop's stock (jars of ink, a crate, a sack, reams of paper) and an
    oak ledge to pass things over."""
    v.box(1, 0, 0, 7, 4, 44, OAK); v.box(41, 0, 0, 47, 4, 44, OAK); v.box(1, 0, 38, 47, 4, 44, OAK)
    v.box(7, 0, 4, 41, 1, 38, ('wood_dark', 1))
    for z in (14, 26): v.box(7, 0, z, 41, 3, z + 2, OAK)
    jars = [('crystal_blue', 3), ('crystal_pink', 3), ('cloth_yellow', 3), ('coal', 3)]
    for k, c in enumerate(jars): v.cyl(11 + k * 8, 1.5, 2.2, 28, 33, c); v.cyl(11 + k * 8, 1.5, 1.6, 33, 35, ('wood_light', 3))
    v.box(9, 0, 16, 18, 3, 23, ('wood_light', 3), seam=('x', 5)); v.ell(23, 1.5, 19, 3.2, 1.5, 3.4, ('cloth_white', 2))
    for k in range(3): v.box(29 + k * 3, 0, 16, 31 + k * 3, 3, 22 - k, PAPER)
    v.box(0, 0, 2, 48, 6, 5, OAK); v.box(0, 5, 2, 48, 6, 4, ('wood', 2))


@piece('bin', 2, 1, 20, True)
def _(v):
    """The Finished Cards bin: an oak bin against the wall, its front planked, a brass label plate."""
    v.box(1, 2, 0, 31, 14, 14, OAK, seam=('z', 5)); v.cut(3, 4, 6, 29, 12, 14); v.box(3, 4, 5, 29, 12, 6, ('wood', 1))
    v.box(12, 13, 6, 20, 14, 10, BRASS, flat=True)


@piece('bin_card', 1, 1, 10)
def _(v):
    """One finished card standing in the bin: its top edge and a corner of its picture."""
    v.box(7, 7, 0, 10, 8, 7, PAPER); v.box(8, 8, 2, 9, 9, 6, ('rarity_rare', 2), flat=True)


@piece('stair_loft', 3, 1, 40)
def _(v):
    """The stair up to the loft: a plain casing and open treads climbing away into the dark."""
    v.box(1, 0, 0, 6, 4, 38, ('wood', 2)); v.box(42, 0, 0, 47, 4, 38, ('wood', 2)); v.box(1, 0, 33, 47, 4, 38, ('wood', 2))
    v.box(6, 0, 0, 42, 1, 33, ('ink', 2))
    for k in range(8): v.box(6, 0, k * 4, 42, 1 + max(0, 3 - k), k * 4 + 2, ('wood', 3))


def bed_piece(name, col):
    @piece(name, 2, 3, 22, True)
    def _(v):
        """A bed, its head to the wall: a carved headboard, a plump pillow, the sheet turned down over a blanket in the room's colour, a footboard."""
        v.box(1, 0, 0, 31, 4, 18, ('wood', 3)); v.box(3, 1, 13, 29, 4, 17, ('wood', 4))                       # headboard
        v.box(2, 4, 0, 30, 40, 7, ('wood', 2))                                                                 # the frame
        v.box(3, 4, 7, 29, 39, 10, ('cloth_white', 3))                                                         # the mattress and sheet
        v.ell(16, 8, 11, 10, 3, 2.2, ('cloth_white', 4))                                                       # the pillow
        v.box(3, 14, 7, 29, 39, 11, col); v.box(3, 14, 10, 29, 17, 11, ('cloth_white', 3))                     # the blanket, the sheet turned over it
        for x in (8, 16, 24): v.box(x, 20, 10, x + 1, 37, 11, shade(col, -1))
        v.box(2, 39, 0, 30, 41, 11, ('wood', 3)); v.box(1, 39, 11, 31, 42, 13, ('wood', 4))                     # the footboard


for _i, _c in enumerate((('cloth_red', 2), ('cloth_blue', 3), ('cloth_green', 3), ('cloth_purple', 3))): bed_piece('bed%d' % _i, _c)


@piece('chest', 2, 1, 20, True)
def _(v):
    """A sea chest: oak boards, iron bands and corners, a brass lock, its lid to the wall."""
    v.box(2, 2, 0, 30, 15, 12, ('wood', 3)); v.xcyl(2, 30, 8.5, 12, 6.0, ('wood', 4))
    for x in (5, 24): v.box(x, 1, 0, x + 3, 16, 19, IRON); v.cut(x, 0, 0, x + 3, 2, 19)
    X, Y, Z = v._grid(); v.m[(v.m >= 0) & ((Y - 8.5) ** 2 + (Z - 12) ** 2 > 6.3 ** 2) & (Z > 12)] = -1
    v.box(14, 15, 7, 18, 16, 11, BRASS, flat=True); v.box(15, 15, 8, 17, 16, 9, ('ink', 2), flat=True)


@piece('door_bed', 3, 1, 40)
def _(v):
    """A bedroom door, standing open: an oak casing round the opening and a glimpse of the room's boards."""
    v.box(1, 0, 0, 7, 4, 38, OAK); v.box(41, 0, 0, 47, 4, 38, OAK); v.box(1, 0, 32, 47, 4, 38, OAK)
    v.box(7, 1, 0, 41, 2, 32, ('bark', 2)); v.box(7, 2, 0, 41, 4, 1, ('bark', 3))
    v.box(2, 3, 2, 6, 4, 30, ('wood', 4)); v.box(42, 3, 2, 46, 4, 30, ('wood', 2))


@piece('stairwell', 3, 3, 24, False)
def _(v):
    """The stairwell upstairs: a railed opening in the floor with the treads going down into the dark, and a newel post at each end."""
    v.box(2, 4, 0, 34, 36, 1, ('ink', 2))
    for k in range(7): v.box(2, 4 + k * 4, 0, 34, 8 + k * 4, max(1, 7 - k), ('bark', 4 - k // 3))
    v.box(0, 2, 0, 2, 38, 12, OAK); v.box(0, 2, 12, 36, 4, 14, ('wood', 4))
    for x in (0, 34): v.box(x, 2, 0, x + 2, 4, 15, ('wood', 4))
    for x in (9, 17, 25): v.box(x, 2, 0, x + 1, 3, 12, ('wood', 2))
    v.box(0, 36, 0, 2, 38, 15, ('wood', 4))


# ---- the small things that make a room lived in
@piece('c_broom', 1, 1, 34, True)
def _(v):
    """A broom leaning on the wall, a dustpan at its foot."""
    v.rod((11, 2, 32), (8, 4, 7), .55, ('wood', 4)); v.box(5, 3, 0, 11, 6, 7, ('straw', 3), seam=('x', 2)); v.box(6, 3, 7, 10, 6, 8, ('cloth_red', 2))
    v.box(11, 9, 0, 16, 13, 1, IRON); v.box(11, 9, 1, 12, 13, 3, IRON); v.box(15, 10, 1, 16, 12, 2, IRON)


@piece('c_boxes', 2, 1, 26, True)
def _(v):
    """Card boxes stacked against the wall, not quite square, a lid off the top one."""
    cs = [('cloth_blue', 3), ('cloth_red', 2), ('cloth_yellow', 3), ('cloth_green', 3), ('wood_light', 3)]
    for i, (x0, y0, z0, w, d, h) in enumerate(((3, 4, 0, 10, 9, 6), (14, 4, 0, 10, 9, 6), (5, 5, 6, 10, 8, 6), (16, 5, 6, 8, 8, 5), (7, 5, 12, 9, 7, 5))):
        v.box(x0, y0, z0, x0 + w, y0 + d, z0 + h, cs[i % len(cs)]); v.box(x0, y0 + d - 1, z0 + 1, x0 + w, y0 + d, z0 + 2, ('ui_paper', 3), flat=True)
    v.box(17, 9, 11, 25, 13, 12, ('wood_light', 4))


@piece('c_cat', 2, 1, 30, True)
def _(v):
    """A little wooden chair with a ginger cat curled up asleep on its seat: its head on its paws, ears up, its tail wrapped round the front."""
    for x in (5, 17):
        for y in (5, 13): v.box(x, y, 0, x + 2, y + 2, 9, ('wood', 2))
    v.box(4, 4, 9, 20, 16, 11, ('wood', 3)); v.box(4, 4, 11, 6, 6, 24, ('wood', 3)); v.box(18, 4, 11, 20, 6, 24, ('wood', 3)); v.box(4, 4, 20, 20, 6, 24, ('wood', 3))
    v.box(6, 4, 14, 18, 5, 16, ('wood', 2))
    F = ('fur_fox', 3); Fd = ('fur_fox', 2)
    v.ell(13, 9.5, 13.2, 5.6, 4.2, 2.6, F)                                                               # the body, curled
    v.ell(8, 11, 13.6, 2.8, 2.6, 2.4, F)                                                                  # the head, resting on the front of the seat
    v.box(6, 11, 15, 7, 12, 17, Fd); v.box(9, 11, 15, 10, 12, 17, Fd)                                     # two ears
    v.box(7, 13, 13, 9, 14, 14, ('fur_fox', 1), flat=True)                                                # a closed eye
    v.rod((18.5, 12.5, 11.8), (10, 13.6, 11.8), .7, Fd)                                                    # the tail round the front
    for x in (12, 15): v.box(x, 7, 15, x + 1, 11, 16, Fd, flat=True)                                     # stripes over its back


@piece('c_mirror', 1, 1, 38, True)
def _(v):
    """0.92.11: a cheval mirror against the wall upstairs: an oak frame on splayed feet, a tall oval of glass with the light running across it."""
    v.box(1, 3, 0, 15, 9, 2, OAK); v.box(1, 3, 2, 3, 9, 3, ('wood', 4)); v.box(13, 3, 2, 15, 9, 3, ('wood', 4))      # the feet
    v.box(1, 5, 2, 3, 7, 33, OAK); v.box(13, 5, 2, 15, 7, 33, OAK)                                          # the two posts
    v.ell(8, 6, 19, 5.6, 1.4, 13.6, ('wood', 4))                                                             # the oval frame
    v.ell(8, 7, 19, 4.4, 1.0, 12.2, ('ice', 4), flat=True)                                                   # the glass
    for k in range(5): v.box(5 + k, 7, 27 - k * 2, 6 + k, 8, 29 - k * 2, ('petal_white', 4), flat=True)    # two streaks of light across it
    for k in range(3): v.box(8 + k, 7, 15 - k * 2, 9 + k, 8, 17 - k * 2, ('petal_white', 4), flat=True)
    v.box(7, 5, 32, 9, 7, 35, ('brass', 4))                                                                  # a brass finial on top


@piece('c_shelf', 2, 1, 16)
def _(v):
    """A small wall shelf: jars of pigment, a potted plant trailing over the edge, a stack of three books."""
    v.box(2, 0, 2, 30, 5, 4, OAK); v.box(4, 0, 0, 6, 3, 2, OAK); v.box(26, 0, 0, 28, 3, 2, OAK)
    for k, c in enumerate((('crystal_blue', 3), ('cloth_orange', 3))): v.cyl(6 + k * 5, 2.5, 1.8, 4, 9, c); v.cyl(6 + k * 5, 2.5, 1.3, 9, 10, ('wood_light', 3))
    v.cyl(18, 2.5, 2.4, 4, 8, ('clay', 3)); v.ell(18, 2.5, 10, 3.4, 2.4, 2.6, ('leaf', 4)); v.box(19, 3, 3, 21, 5, 8, ('leaf', 3))
    for k, c in enumerate((('cloth_red', 2), ('cloth_navy', 3), ('cloth_green', 2))): v.box(23, 1, 4 + k * 2, 29, 4, 6 + k * 2, c)


def poster_piece(name, bg, art, band):
    @piece(name, 1, 1, 22)
    def _(v):
        """A tournament poster pinned to the wall: a coloured sheet, a creature's shape and a band of title colour (no words)."""
        v.box(2, 0, 0, 14, 1, 18, bg, flat=True); v.box(4, 0, 7, 12, 1, 15, art, flat=True); v.box(5, 0, 11, 11, 1, 13, shade(art, 1), flat=True)
        v.box(3, 0, 2, 13, 1, 5, band, flat=True); v.box(7, 0, 16, 9, 1, 17, ('iron', 4), flat=True)


poster_piece('c_poster0', ('ui_paper', 3), ('cloth_blue', 3), ('cloth_red', 2))
poster_piece('c_poster1', ('cloth_yellow', 3), ('cloth_red', 2), ('cloth_navy', 2))
poster_piece('c_poster2', ('cloth_teal', 3), ('cloth_white', 3), ('cloth_orange', 3))


@piece('c_notes', 2, 1, 22)
def _(v):
    """A cork board of orders and notes, pinned up anyhow."""
    v.box(2, 0, 2, 30, 2, 20, ('wood', 2)); v.box(3, 1, 3, 29, 2, 19, ('leather', 4), flat=True)
    for (x, z, w, h, c) in ((5, 11, 6, 6, ('ui_paper', 4)), (12, 12, 5, 5, ('cloth_yellow', 4)), (19, 9, 7, 8, ('ui_paper', 3)), (8, 4, 7, 5, ('cloth_pink', 4)), (18, 4, 6, 4, ('ui_paper', 4))):
        v.box(x, 1, z, x + w, 2, z + h, c, flat=True); v.box(x + w // 2, 1, z + h - 1, x + w // 2 + 1, 2, z + h, ('cloth_red', 2), flat=True)


@piece('c_plant', 1, 1, 30, True)
def _(v):
    """A potted plant by the wall: a round clay pot and a bushy plant, its leaves lit from the top left."""
    v.cyl(8, 9, 4.0, 0, 7, ('clay', 3), taper=-.15); v.cyl(8, 9, 4.5, 6, 8, ('clay', 4)); v.cyl(8, 9, 3.4, 7, 8, ('wood_dark', 1))
    for (cx, cy, cz, rx, ry, rz, t) in ((8, 9, 12, 6.0, 4.6, 4.6, 3), (5, 9, 16, 3.6, 3.4, 3.4, 4), (11, 9.5, 16.5, 3.6, 3.4, 3.4, 3), (8, 10, 19.5, 3.2, 3.0, 3.0, 4)):
        v.ell(cx, cy, cz, rx, ry, rz, ('leaf', t))


@piece('c_crate', 1, 1, 18, True)
def _(v):
    """An open crate of blank card stock, waiting to be printed."""
    v.box(1, 3, 0, 15, 14, 10, ('wood_light', 3), seam=('z', 4)); v.cut(3, 5, 3, 13, 12, 10); v.box(3, 5, 2, 13, 12, 3, ('wood_light', 1))
    v.box(4, 6, 3, 12, 11, 8, PAPER); v.box(4, 6, 8, 12, 11, 9, ('ui_paper', 3))                      # a block of blank card stock, its top a step shaded


@piece('c_rolls', 2, 1, 20, True)
def _(v):
    """Rolls of paper stood on end by the wall, and one lying in front."""
    for k, x in enumerate((6, 12, 18)): v.cyl(x, 6, 2.8, 0, 16 - k * 2, ('ui_paper', 4)); v.cyl(x, 6, 1.0, 15 - k * 2, 16 - k * 2, ('wood_light', 2))
    v.xcyl(4, 26, 12, 3, 2.8, ('ui_paper', 3))


@piece('c_mop', 1, 1, 34, True)
def _(v):
    """A mop in its bucket."""
    v.cyl(8, 9, 4.0, 0, 7, IRON); v.cyl(8, 9, 3.2, 6, 7, ('water', 4)); v.rod((8, 9, 4), (10, 6, 30), .9, ('wood', 4)); v.ell(8, 9, 6.5, 3, 3, 1.6, ('cloth_white', 2))


@piece('c_mugs', 1, 1, 8)
def _(v):
    """Two mugs left on a table."""
    v.cyl(5, 8, 2.0, 0, 4, ('cloth_white', 3)); v.cyl(5, 8, 1.4, 3, 4, ('bark', 2)); v.box(7, 8, 1, 8, 9, 3, ('cloth_white', 3))
    v.cyl(10, 10, 2.0, 0, 4, ('clay', 4)); v.cyl(10, 10, 1.4, 3, 4, ('bark', 2))


@piece('lamp_small', 1, 1, 14)
def _(v):
    """A small oil lamp on a bracket upstairs, its glass glowing at night (drawn lit: the game shows it only after dark)."""
    v.box(7, 0, 2, 9, 3, 4, ('iron', 4)); v.cyl(8, 3, 2.2, 4, 10, ('light_warm', 2), glow=True); v.cyl(8, 3, 2.6, 10, 11, ('iron', 4)); v.box(7, 3, 6, 9, 5, 8, ('fire', 5), glow=True)


@piece('lamp_small_off', 1, 1, 14)
def _(v):
    v.box(7, 0, 2, 9, 3, 4, ('iron', 4)); v.cyl(8, 3, 2.2, 4, 10, ('ice', 4)); v.cyl(8, 3, 2.6, 10, 11, ('iron', 4))


# ==================================================================== packing
def main():
    strips = {'w_shop': w_shop(), 'w_back': w_back(), 'w_plain': w_plain(), 'w_loft': w_loft(), 'w_top': w_top()}
    items = dict(strips); items.update(OUT)
    names = sorted(items, key=lambda n: (-items[n].height, n)); W = 512; x = y = rowh = 0; meta = {}
    for n in names:
        im = items[n]
        if x + im.width > W: x = 0; y += rowh + 1; rowh = 0
        meta[n] = [x, y, im.width, im.height, REF.get(n, 0)]; x += im.width + 1; rowh = max(rowh, im.height)
    atlas = Image.new('RGBA', (W, y + rowh), (0, 0, 0, 0))
    for n in names: atlas.paste(items[n], tuple(meta[n][:2]))
    atlas.save(P('assets/interior/room.png')); json.dump(meta, open(P('data/room.json'), 'w'), indent=0)
    for n in names:
        if n.startswith('w_'): print(report_line(report(items[n], PAL, 'decal', n)))
        else: print(report_line(report(items[n], PAL, 'small' if items[n].width * items[n].height <= 400 else 'sprite', n)))
    look([(n, items[n]) for n in names], os.path.join(PREVIEW, 'cityin_room.png'), scale=4, cols=8)
    print(len(meta), 'pieces', atlas.size)


if __name__ == '__main__':
    main()
