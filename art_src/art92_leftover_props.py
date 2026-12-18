# 0.92.0 (task leftover): the props atlas cells that no art helper owned and that were still the 0.91 pixels. Each is redrawn in its own
# cell (same place and size, data/props.json), standing on row h - 3 with a soft contact shadow, lit from the top left, outlined 1 px in a
# dark step of each part's own ramp. What the game shows them as (src/world.gd _poi_spawn):
#   chest, chest_open   a chest in the wild, and the same once looted; also the reliquary a beaten boss leaves
#   statue              "Old statue": a shrine where you leave an offering (a zone's plan names it)
#   spring              "Clear spring": a pool to drink from (it gets a cool light)
#   den                 "Alpha den": where a zone's alpha beast lairs
#   boss_door           the Sealed Vault on the Sealed Isle: four sockets for the four region relics
#   dungeon_gate, stairs, hero_statue, fence, rock_ore, pig_coal: no longer shown by the game in 0.92 (the dungeon mouths, ladders,
#                       the Founder's Statue fixture, the Rope Barrier fixture, each region's own ore node and the coal seam took their
#                       places), redrawn anyway so nothing in the atlas is left in the old style.
import os, sys
import numpy as np
from art92_leftover_common import *

PROPS = load_json('data/props.json')

# ------------------------------------------------------------------------------------------------ chests and the old statue (drawn pixel by pixel)
def grid_pix(rows, legend, w, h):
    """A Pix from rows of characters. A row is a string of w characters, or (x0, string) to start it at column x0; '.' is empty and
    every other character is (ramp, step) from legend."""
    c = Pix(w, h)
    for y, row in enumerate(rows):
        x0, txt = (row if isinstance(row, tuple) else (0, row))
        assert x0 + len(txt) <= w, (y, row)
        for i, ch in enumerate(txt):
            if ch != '.': c.px(x0 + i, y, *legend[ch])
    return c

CHEST = {'H': ('wood', 5), 'U': ('wood', 4), 'V': ('wood', 3), 'v': ('wood', 2), 'W': ('wood', 2), 'w': ('wood', 1), 'd': ('wood_dark', 1),
         'C': ('brass', 4), 'B': ('brass', 3), 'b': ('brass', 2), 'G': ('gold', 4), 'g': ('gold', 3), 'k': ('ink', 1),
         'L': ('wood_light', 2), 'l': ('wood_light', 1)}
CHEST_BODY = ["...WWCBWWWWWCBWWww..",                     # the box below its rim: oak planks, two brass straps, the right end in shade
              "...wwCBwwwwwCBwwdd..",
              "...WWCBWWWWWCBWWww..",
              "...WWCBWWWWWCBWWww..",
              "...wwBbwwwwwBbwwww.."]

def chest():
    """A chest shut: a domed oak lid over an oak box, both banded in brass, a gold lock plate with its keyhole across the seam."""
    rows = ["....................", "....................",
            ".....CBUUUUUCBVVv...",                       # the dome, lit on its crown
            "....UCBHHHUUCBVVvv..",
            "...VUCBUUUUUCBVVvv..",
            "...VVCBVVVVVCBVVvv..",                       # the lid's front
            "...VVCBVVVVVCBVVvv..",
            "...VVCBVGGgVCBVVvv..",
            "...BBBBBGGgBBBBBbb..",                       # its brass rim
            "...dddddGkgddddddd..",                       # the seam, and the lock over it
            "...WWCBWGkgWCBWWww..",
            "...WWCBWgggWCBWWww.."] + CHEST_BODY[1:] + ["....................", "...................."]
    return finish(grid_pix(rows, CHEST, 20, 18), (10, 16.2, 8.5, 1.9))

def chest_open():
    """The same chest open and empty: the lid thrown back stands up behind it, its pale lining framed by the dome's edges, a dark line
    of shade at the hinge, and the box's lit top edges round a dark, empty inside."""
    rows = ["",
            (4, "bBBBBGGgBBBBb"),                         # the lid's front edge, now its top, with the hasp
            (3, "BWWWWWWWWWWWWWb"),                       # its inside, framed by the brass bands round its edge
            (3, "BWWWWWWWWWWWWWb"),
            (3, "BwwwwwwwwwwwwWb"),
            (3, "Bwwwwwwwwwwwwwb"),
            (3, "ddddddddddddddd"),                       # the shade along the hinge
            (3, "UUUUUUUUUUUUUVV"),                       # the box's far edge, lit
            (3, "UwwwwwwwwwwwwVv"),                       # its inside: the back wall in shade, the floor dark
            (3, "UwdddddddddddVv"),
            (3, "CCCCCCCCCCCCCBb")] + CHEST_BODY + ["", ""]
    return finish(grid_pix(rows, CHEST, 20, 18), (10, 16.2, 8.5, 1.9))

STONE = {'5': ('stone', 5), '4': ('stone', 4), '3': ('stone', 3), '2': ('stone', 2), '1': ('stone', 1),
         'm': ('leaf_dark', 4), 'n': ('leaf_dark', 3), 'o': ('leaf_dark', 2)}

def statue():
    """An old statue in the wild: a fox spirit sitting up on a plinth, ears high, its tail curled round its forepaws, worn grey stone
    with moss on its crown, its haunch and its plinth (the old guardians of the zones, to whom travellers leave offerings).
    Four legs: the forelegs straight down the front, the hind legs folded under the haunches; nothing is carved on it."""
    rows = ["",
            (8, "4......3"),                              # the ear tips
            (7, "454....332"),
            (7, "4224..3212"),                            # the ears, their insides in shade
            (7, "4224..3212"),
            (6, "442244332122"),
            (6, "m44444433322"),                          # the crown
            (6, "mm5444433322"),
            (6, "441144331122"),                          # the eyes
            (6, "444444433322"),
            (7, "4444433332"),                            # the cheeks narrow to the muzzle
            (8, "44443332"),
            (9, "444332"),
            (10, "4332"),
            (10, "3112"),                                 # the nose at its tip
            (9, "343322"),                                # the chin and throat
            (8, "34544322"),                              # the chest, its ruff catching the light
            (7, "4445443222"),
            (7, "4444433222"),
            (6, "444444332222"),
            (5, "44444433322222"),                        # the haunches come out either side
            (5, "44414422331222"),                        # the forelegs straight down the front
            (4, "m444144223312222"),
            (4, "mm44144223312222"),
            (4, "n444144223312222"),
            (4, "4444144223312222"),
            (4, "4444144223312222"),
            (4, "4444155443312222"),                      # the forepaws
            (4, "4455554444433222"),                      # the tail curled round in front of them
            (4, "3444444333332221"),
            (3, "mm5555555555555554"),                    # the plinth's lit cap
            (3, "nm4444444444444443"),
            (4, "3333313333333322"),
            (4, "3333331333333322"),
            (4, "3333332333333322"),
            (4, "3333333333333322"),
            (3, "333333333333333n32"),
            (3, "2222222222222onno1"),
            "", ""]
    c = grid_pix(rows, STONE, 24, 40)
    return finish(c, (12, 38.5, 10.5, 2.0))

def _plinth(c, x0, x1, top, gy, ramp):
    """A stone plinth: a lit cap, the die (front lit, right end shaded), a wider foot."""
    hi = 5 if len(PAL.ramp(ramp)) > 5 else 4
    c.box(x0, top, x1 + 1, top + 2, ramp, hi - 1); c.hline(x0, x1, top, ramp, hi)
    c.box(x0 + 1, top + 2, x1, gy - 1, ramp, 3); c.box(x1 - 2, top + 2, x1, gy - 1, ramp, 2)
    c.box(x0, gy - 1, x1 + 1, gy + 1, ramp, 2); c.hline(x0, x1, gy - 1, ramp, 3)

def hero_statue():
    """The Founder's Statue: a hero carved in pale stone on a plinth with a plain brass plaque, sword raised high in the right hand,
    round shield on the left arm, cloak behind, like the shop's own statue (a fixture; this cell is its picture in the props atlas)."""
    w, h = 24, 40; c = Pix(w, h); br = 'stone'; gy = 37
    _plinth(c, 3, 20, 30, gy, 'stone')
    c.box(8, 32, 16, 35, 'brass', 3); c.hline(8, 15, 32, 'brass', 4); c.hline(8, 15, 34, 'brass', 2)     # a plain brass plaque
    cloak = c.poly([(9, 12), (15, 12), (17, 29), (7, 29)]); c.fill(cloak, br, 1)         # the cloak hangs behind
    c.box(9, 23, 11, 30, br, 4); c.box(13, 23, 15, 30, br, 2)                            # legs, apart, feet on the plinth
    c.hline(8, 10, 29, br, 4); c.hline(13, 15, 29, br, 2)
    tunic = c.poly([(9, 13), (15, 13), (16, 24), (8, 24)]); c.fill(tunic, br, 3); c.fill(tunic & (c.xx >= 13), br, 2)
    c.fill(tunic & (c.xx <= 9), br, 4); c.hline(8, 15, 19, br, 2)                       # its belt
    c.box(9, 12, 16, 14, br, 4); c.box(14, 12, 16, 14, br, 3)                            # shoulders
    head = c.ell(12, 8.6, 2.8, 3.1); c.fill(head, br, 3); c.fill(head & (c.xx <= 11) & (c.yy <= 8), br, 5); c.fill(head & (c.xx >= 13), br, 2)
    c.box(11, 11, 14, 13, br, 2)                                                         # the neck
    c.box(15, 7, 17, 14, br, 4); c.vline(16, 8, 13, br, 2)                               # the right arm, raised
    c.box(15, 5, 18, 7, br, 4); c.px(17, 6, br, 2)                                       # the fist on the grip
    c.hline(14, 18, 4, br, 3)                                                            # the guard
    c.box(16, 1, 17, 4, br, 5); c.vline(17, 1, 3, br, 3)                                 # the blade
    shield = c.ell(7.5, 18.5, 3.6, 4.2); c.fill(shield, br, 3); c.fill(shield & (c.xx <= 6) & (c.yy <= 17), br, 4)
    c.fill(shield & (c.xx >= 9), br, 2); c.px(7, 18, br, 5); c.px(8, 19, br, 2)          # its boss
    return finish(c, (12, 38.5, 10.5, 2.0))

# ------------------------------------------------------------------------------------------------ the clear spring
def _stone(c, x, y, rx, ry, ramp='stone', top=0.5):
    """One rounded stone in three tones: its top lit, its front a step down, its right side in shade, with a dark seam where it meets
    the next one."""
    e = c.ell(x, y, rx, ry) & (c.yy < c.h - 2)
    c.fill(e, ramp, 1)
    inner = c.ell(x - 0.3, y - 0.3, rx - 0.8, ry - 0.8)
    c.fill(inner, ramp, 3)
    c.fill(inner & (c.yy + 0.5 < y - ry * (0.5 - top) + 0.5), ramp, 4)               # the top face
    c.fill(inner & (c.xx + 0.5 > x + rx * 0.4) & (c.yy + 0.5 > y - ry * 0.1), ramp, 2)
    return e

def spring():
    """A clear spring: a pool ringed by big rounded stones, the water a bright clear teal, deep in the middle, pale in the shallows,
    with ripples and a glint; moss on the stones and a clump of reeds growing between them at the back."""
    w, h = 34, 22; c = Pix(w, h); cx = 16.5
    for (x, y, rx, ry, r) in ((6.0, 7.6, 3.6, 2.6, 'stone'), (11.5, 6.2, 3.6, 2.3, 'stone_warm'), (17.0, 5.9, 3.8, 2.2, 'stone'),
                              (22.5, 6.2, 3.6, 2.3, 'stone'), (27.5, 7.8, 3.6, 2.6, 'stone_warm'), (3.6, 11.8, 3.0, 3.2, 'stone'), (30.2, 12.0, 3.0, 3.2, 'stone')):
        _stone(c, x, y, rx, ry, r, top=0.3)
    water = c.ell(cx, 11.4, 12.4, 4.6)
    c.fill(water, 'water_teal', 4)
    c.fill(water & c.ell(cx + 0.5, 11.8, 7.6, 2.4), 'water_teal', 3)                  # deeper in the middle
    c.fill(water & (c.yy <= 8), 'water_teal', 2)                                        # the back stones' shade on the water
    for (x0, x1, y) in ((8, 11, 10), (19, 22, 12), (12, 13, 13), (23, 24, 9)): c.hline(x0, x1, y, 'water_teal', 6)      # ripples catching the light
    c.px(9, 10, 'foam', 1); c.px(20, 12, 'foam', 1)
    for (x, y, rx, ry, r) in ((7.0, 16.0, 4.0, 3.0, 'stone'), (13.5, 17.0, 3.8, 2.7, 'stone_warm'), (20.0, 17.0, 3.8, 2.7, 'stone'), (26.2, 16.0, 4.0, 3.0, 'stone')):
        e = _stone(c, x, y, rx, ry, r, top=0.55)
    c.fill(water & ~c.ell(cx, 11.0, 11.4, 3.8) & (c.yy >= 12) & (c.m == c.mat('water_teal')), 'water_teal', 5)    # pale shallows by the near stones
    for (x, y, st) in ((5, 6, 4), (6, 6, 4), (7, 6, 4), (5, 7, 3), (6, 7, 3), (26, 6, 4), (27, 6, 4), (28, 6, 4), (27, 7, 3), (28, 7, 3),
                      (24, 14, 4), (25, 14, 4), (26, 14, 4), (12, 15, 4), (13, 15, 4), (14, 15, 4)):
        c.px(x, y, 'leaf_dark', st)                                                     # moss on the stones, in clumps
    for (x0, y0, x1, y1, st) in ((8, 6, 7, 1, 3), (9, 6, 10, 0, 2), (10, 6, 12, 2, 3), (7, 6, 5, 2, 2)):    # reeds between two back stones
        c.line(x0, y0, x1, y1, 'reed', st)
    c.box(9, 1, 11, 4, 'bark', 3); c.px(9, 1, 'bark', 4); c.vline(10, 0, 0, 'reed', 2)   # a bulrush head on the tallest
    return finish(c, (16.5, 19.6, 15.5, 2.1))

# ------------------------------------------------------------------------------------------------ the alpha den
def den():
    """An alpha's den: a low dome of dug earth with a big dark burrow arching into it at its foot, its brow held up by two stones,
    roots hanging over the mouth, claw marks raked down its flank, gnawed bones thrown out in front."""
    w, h = 48, 30; c = Pix(w, h); gy = 27; cx = 24
    mound = c.ell(cx, 28.5, 22.5, 19.5) & (c.yy <= gy)
    c.sphere(mound, 'dirt', cx - 5, 20, 26, 19, [0.40, 0.60, 0.80], first=2, amb=0.15)
    c.fill(mound & (c.yy >= gy), 'dirt', 2)
    arch = (c.rect(16, 19, 33, gy + 1) | c.ell(24.5, 19.5, 8.5, 6.5)) & (c.yy <= gy)
    c.fill(arch, 'dirt', 2)                                                              # the worn lip of the burrow
    hole = (c.rect(17, 19, 32, gy + 1) | c.ell(24.5, 19.5, 7.5, 5.5)) & (c.yy <= gy)
    c.fill(hole, 'soil', 1); c.fill(hole & c.ell(25, 23.5, 6.0, 5.5), 'ink', 1); c.fill(hole & c.ell(25.5, 26, 4.0, 3.2), 'ink', 0)
    for (x, ys) in ((20, (14, 17)), (23, (14, 18)), (26, (14, 16)), (29, (15, 18))):   # roots hanging over the mouth
        c.vline(x, ys[0], ys[1], 'bark_dark', 3)
    c.pts([(21, 15), (24, 15), (28, 16)], 'bark_dark', 3)
    for (x, y, rx, ry, r) in ((15.2, 24.0, 3.6, 3.6, 'stone'), (34.0, 23.6, 3.8, 4.0, 'stone'), (11.2, 26.2, 2.4, 1.8, 'stone_warm')):
        _stone(c, x, y, rx, ry, r, top=0.4)
    for k in range(3):                                                                   # claw marks raked down its left flank
        c.line(9 + k * 3, 13 + k, 12 + k * 3, 19 + k, 'dirt', 1)
        c.line(8 + k * 3, 13 + k, 11 + k * 3, 19 + k, 'dirt', 6)
    for (x, y) in ((30, 11), (31, 11), (36, 14), (16, 12), (17, 12)): c.px(x, y, 'dirt', 6)    # pebbles on its crown
    # a gnawed long bone lying in front, right of the mouth, and a rib by the left stone
    c.box(36, 25, 43, 27, 'fur_cream', 3); c.hline(36, 42, 25, 'fur_cream', 4); c.hline(36, 42, 26, 'fur_cream', 2)
    for x in (35, 42): c.box(x, 24, x + 2, 28, 'fur_cream', 3); c.px(x, 24, 'fur_cream', 4)
    c.pts([(6, 24), (7, 23), (8, 23), (9, 23), (10, 24)], 'fur_cream', 3); c.pts([(6, 25), (10, 25)], 'fur_cream', 2)
    return finish(c, (cx, 27.4, 22.5, 2.4))

# ------------------------------------------------------------------------------------------------ the Sealed Vault
REGION_GEMS = (('magic_green', 'Greenlands'), ('magic_teal', 'Tidelands'), ('magic_gold', 'Drylands'), ('crystal_violet', 'High Reaches'))

def _portal(c, ramp, gy):
    """A heavy stone portal 44 wide: two piers of big blocks, a lintel with a stepped cornice, and two broad steps before it."""
    for (x0, x1) in ((3, 11), (36, 44)):                                                 # the piers
        c.box(x0, 9, x1 + 1, gy - 2, ramp, 3); c.vline(x0, 9, gy - 3, ramp, 4); c.box(x1 - 1, 9, x1 + 1, gy - 2, ramp, 2)
        for y in (17, 25, 33): c.hline(x0, x1, y, ramp, 2)                              # the joints between their blocks
        for y in (13, 21, 29, 37): c.px(x0 + 4, y, ramp, 2)
    c.box(2, 4, 46, 10, ramp, 3); c.hline(2, 45, 4, ramp, 5 if len(PAL.ramp(ramp)) > 5 else 4); c.hline(2, 45, 9, ramp, 2)   # the lintel
    c.box(5, 1, 43, 4, ramp, 4); c.hline(5, 42, 1, ramp, 5 if len(PAL.ramp(ramp)) > 5 else 4)                          # its cornice
    for x in (12, 20, 28, 36): c.vline(x, 5, 8, ramp, 2)
    c.box(1, gy - 2, 47, gy + 1, ramp, 3); c.hline(1, 46, gy - 2, ramp, 4); c.hline(1, 46, gy, ramp, 2)      # the steps

def boss_door():
    """The Sealed Vault: a squat temple front of old dark stone, stepped up to a raised block over the door, and in it a great iron
    double door banded in bronze, shut by a round gold seal that holds four sockets, one for each region's relic, each set with a stone
    of that region's colour (green, sea-teal, sand-gold, violet). Moss in the joints of its steps."""
    w, h = 48, 50; c = Pix(w, h); gy = 47; st = 'slate'
    c.box(15, 1, 33, 5, st, 4); c.hline(15, 32, 1, st, 5); c.vline(32, 2, 4, st, 2)    # the raised block over the door
    c.box(7, 5, 41, 8, st, 3); c.hline(7, 40, 5, st, 5); c.hline(7, 40, 7, st, 2)        # a step down
    for x in (14, 20, 27, 34): c.vline(x, 6, 6, st, 2)
    c.box(2, 8, 46, 11, st, 4); c.hline(2, 45, 8, st, 5); c.hline(2, 45, 10, st, 2)      # the cornice
    c.box(3, 11, 45, 15, st, 3); c.hline(3, 44, 14, st, 2)                               # the lintel
    for x in (11, 19, 28, 36): c.vline(x, 11, 13, st, 2)
    for (x0, x1) in ((3, 11), (36, 44)):                                                 # the piers, in courses of big blocks
        c.box(x0, 15, x1 + 1, gy - 2, st, 3); c.vline(x0, 15, gy - 3, st, 4); c.box(x1 - 1, 15, x1 + 1, gy - 2, st, 2)
        for y in (22, 30, 38): c.hline(x0, x1, y, st, 2)
        for y in (18, 26, 34, 42): c.px(x0 + 4, y, st, 2)
    c.box(1, gy - 2, 47, gy + 1, st, 3); c.hline(1, 46, gy - 2, st, 4); c.hline(1, 46, gy, st, 2)   # the step
    arch = c.rect(12, 19, 36, gy - 2) | c.ell(24, 19, 12, 5.5)
    c.fill(arch & (c.yy >= 15), st, 1)                                                   # the deep reveal round the door
    door = (c.rect(13, 20, 35, gy - 2) | c.ell(24, 20, 11, 4.6)) & (c.yy >= 16)
    c.fill(door, 'iron', 2); c.fill(door & (c.xx <= 15), 'iron', 3); c.fill(door & (c.xx >= 32), 'iron', 1)
    for x in (17, 20, 28, 31): c.vline(x, 18, gy - 4, 'iron', 1)                        # the planks of each leaf
    c.vline(24, 16, gy - 3, 'ink', 1)                                                    # where the two leaves meet
    for y in (22, 39):                                                                    # bronze bands across both leaves, riveted
        c.box(13, y, 35, y + 2, 'brass', 2); c.hline(13, 34, y, 'brass', 3)
        for x in (15, 21, 27, 33): c.px(x, y + 1, 'brass', 4)
    c.box(13, gy - 4, 35, gy - 2, 'iron', 1)                                             # the door's dark foot
    sy = 31
    seal = c.ell(24, sy, 6.6, 6.6)                                                       # the round seal across the meeting of the leaves
    c.fill(seal, 'gold', 3); c.fill(seal & c.ell(23, sy - 1, 5.0, 5.0) & (c.xx + c.yy <= 22 + sy), 'gold', 4)
    c.fill(seal & ~c.ell(24, sy, 5.6, 5.6), 'gold', 2)
    c.fill(c.ell(24, sy, 1.8, 1.8), 'gold', 1); c.px(24, sy, 'gold', 3)                  # its boss
    for (gx, gy2), (ramp, _nm) in zip(((24, sy - 5), (29, sy), (24, sy + 5), (19, sy)), REGION_GEMS):    # the four sockets
        c.box(gx - 1, gy2 - 1, gx + 2, gy2 + 2, 'gold', 1)
        c.px(gx, gy2, ramp, 3); c.px(gx - 1, gy2 - 1, ramp, 4); c.px(gx + 1, gy2 + 1, ramp, 1); c.px(gx - 1, gy2 + 1, ramp, 2); c.px(gx + 1, gy2 - 1, ramp, 2)
        c.px(gx, gy2 - 1, ramp, 3); c.px(gx - 1, gy2, ramp, 3); c.px(gx + 1, gy2, ramp, 2); c.px(gx, gy2 + 1, ramp, 2)
    for (x, y) in ((2, 45), (3, 45), (4, 45), (2, 44), (43, 45), (44, 45), (45, 45), (44, 44), (8, 8), (9, 8), (10, 8), (38, 8), (39, 8)):
        c.px(x, y, 'leaf_dark', 4 if y in (8, 44) else 3)                                # moss on the step and the cornice
    return finish(c, (24, 48.0, 23.0, 2.0))

def dungeon_gate():
    """A dungeon gate: the same kind of portal in plain grey stone, open, its dark doorway going down by steps into the ground."""
    w, h = 48, 50; c = Pix(w, h); gy = 47; st = 'stone'
    _portal(c, st, gy)
    arch = c.rect(12, 14, 36, gy - 2) | c.ell(24, 15, 12, 6.5)
    c.fill(arch & (c.yy >= 9), st, 2)
    hole = (c.rect(14, 16, 34, gy - 2) | c.ell(24, 16.5, 10, 5.0)) & (c.yy >= 11)
    c.fill(hole, 'ink', 0)
    for i, y in enumerate(range(gy - 4, 30, -3)):                                        # steps going down into the dark, fading
        sst = max(0, 3 - i)
        if sst <= 0: break
        c.box(15 + i, y, 34 - i, y + 1, st, sst); c.box(15 + i, y + 1, 34 - i, y + 3, 'ink', 1)
    c.box(22, 6, 27, 11, st, 4); c.hline(22, 26, 6, st, 5); c.vline(26, 7, 10, st, 2)
    for x in (12, 35): c.vline(x, 16, gy - 3, st, 3)
    return finish(c, (24, 48.0, 23.0, 2.0))

def stairs():
    """Stairs down: a stone kerb round a square opening, its steps going down into the dark, each lower step a tone darker."""
    w, h = 32, 30; c = Pix(w, h); gy = 27; st = 'stone'
    c.box(2, 3, 30, gy + 1, st, 4); c.hline(2, 29, 3, st, 5); c.vline(2, 3, gy, st, 5)
    c.box(27, 3, 30, gy + 1, st, 3); c.box(2, gy - 2, 30, gy + 1, st, 2); c.hline(2, 29, gy - 2, st, 3)   # the right side and the front face
    for x in (9, 16, 23): c.vline(x, 3, 5, st, 3)                                       # the kerb's joints
    c.box(6, 7, 26, gy - 3, 'ink', 0)                                                    # the opening
    for i, y in enumerate((7, 11, 15, 19)):
        sst = 4 - i
        c.box(6, y, 26, y + 2, st, sst); c.box(6, y + 2, 26, y + 4, st, max(1, sst - 2))
        if sst - 2 < 1: c.box(6, y + 2, 26, y + 4, 'ink', 1)
    c.box(6, 7, 8, gy - 3, st, 2); c.vline(6, 7, gy - 4, st, 1)                          # the side wall of the stairwell in shade
    return finish(c, (16, 28.2, 15.0, 1.6))

# ------------------------------------------------------------------------------------------------ small things
def fence():
    """A length of rope barrier (the Rope Barrier's old cell): two brass posts on round feet, a red velvet rope sagging between them."""
    w, h = 16, 16; c = Pix(w, h); gy = 13
    for x in (2, 11):
        c.box(x, 3, x + 3, gy - 1, 'brass', 3); c.vline(x, 3, gy - 2, 'brass', 4); c.vline(x + 2, 3, gy - 2, 'brass', 2)   # the posts
        c.box(x, 1, x + 3, 3, 'brass', 4); c.px(x + 2, 2, 'brass', 3)                    # their round tops
        c.box(x - 1, gy - 1, x + 4, gy + 1, 'brass', 3); c.hline(x - 1, x + 3, gy - 1, 'brass', 4); c.hline(x - 1, x + 3, gy, 'brass', 2)   # feet
    for (x, y) in ((5, 4), (6, 5), (7, 5), (8, 5), (9, 5), (10, 4)): c.px(x, y, 'cloth_red', 3); c.px(x, y + 1, 'cloth_red', 1)   # the rope
    return finish(c, (8, 14.2, 7.0, 1.4))

def _rock(c, st, top, front, side, amb=0.12):
    facets(c, [(top, (-0.3, -0.92, 0.5)), (front, (-0.2, 0.2, 1.0)), (side, (0.95, 0.05, 0.4))], st, amb=amb)

def rock_ore(seed=41):
    """Ore in the rock: a grey boulder with copper-red ore showing through it in lumps along a seam, each lump catching the light.
    (The game sets each region's own ore node in its place; this is the plain one.)"""
    w, h = 30, 24; c = Canvas(w, h, PAL, seed); st = c.material('stone'); cu = c.material('copper')
    top = [(4, 11), (7, 6), (12, 3), (19, 3), (24, 6), (21, 10), (12, 11)]
    front = [(2, 21), (3, 14), (4, 11), (12, 11), (21, 10), (21, 21)]
    side = [(21, 21), (21, 10), (24, 6), (28, 12), (27, 21)]
    _rock(c, st, top, front, side)
    c.add(c.rect(0, 18, w, h) & (c.m == st), -0.14)
    for (nx, ny, rx, ry) in ((8, 8, 2.0, 1.4), (14, 6, 1.7, 1.2), (10, 15, 2.3, 1.6), (17, 14, 1.8, 1.4), (24, 13, 1.4, 1.6)):
        m = c.ellipse(nx, ny, rx, ry) & (c.m >= 0)
        c.sphere(m, cu, nx - 0.7, ny - 0.7, rx + 1.2, ry + 1.0, amb=0.10)
        c.step(int(round(nx - rx * 0.4)), int(round(ny - ry * 0.5)), cu, 4)
    return canvas_finish(c, (15, 21.5, 13.5, 2.6), steps={st: ([0.40, 0.70], 2), cu: ([0.40, 0.70], 1)})

def _chunk(c, x, y, w, h, ramp, lean=0):
    """An angular lump: a lit top (a skewed quad), its front a step down, its right side in shade."""
    d = max(2, h // 3)
    top = [(x, y + d), (x + 1 + lean, y), (x + w + lean, y), (x + w, y + d)]
    front = [(x, y + d), (x + w, y + d), (x + w - 1, y + h), (x + 1, y + h)]
    side = [(x + w, y + d), (x + w + lean, y), (x + w + 2 + lean, y + d - 1), (x + w + 1, y + h - 1), (x + w - 1, y + h)]
    c.fill(c.poly(front), ramp, 2); c.fill(c.poly(side), ramp, 1); c.fill(c.poly(top), ramp, 3)

def pig_coal():
    """Coal for black ink: a heap of matte black lumps broken out of the ground, each a few flat faces with a dull grey top where the
    light catches it, on a bed of grey stone so it reads on any ground; one fresh break shows a brighter face."""
    w, h = 28, 24; c = Pix(w, h); gy = 21
    bed = c.ell(13.5, 18.5, 12.0, 4.0) & (c.yy <= gy)
    c.fill(bed, 'stone', 3); c.fill(bed & (c.yy <= 16), 'stone', 4); c.fill(bed & (c.yy >= 20), 'stone', 2)
    for (x, y, cw, ch, ln) in ((3, 11, 6, 7, -1), (14, 5, 6, 8, 1), (8, 7, 6, 9, 0), (17, 12, 6, 7, 1), (10, 14, 6, 6, 0)):
        _chunk(c, x, y, cw, ch, 'coal', ln)
    c.hline(9, 13, 7, 'coal', 4); c.hline(15, 18, 5, 'coal', 4)                         # fresh breaks catching the light
    return finish(c, (14, 21.5, 12.5, 2.4))


PIECES = {'chest': chest, 'chest_open': chest_open, 'statue': statue, 'hero_statue': hero_statue, 'spring': spring, 'den': den,
          'boss_door': boss_door, 'dungeon_gate': dungeon_gate, 'stairs': stairs, 'fence': fence, 'rock_ore': rock_ore, 'pig_coal': pig_coal}

def build(only=None):
    return [(k, fn()) for k, fn in PIECES.items() if not only or k in only]

def install(only=None):
    items = build(only); paste_cells(items); return items

if __name__ == '__main__':
    items = install(sys.argv[1:] or None)
    report_all(items, parts={'pig_coal': 1})
