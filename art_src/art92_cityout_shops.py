# 0.92.0: the shops of Inkhaven's square (city2_*), the two stalls on it (npc_stall2_*), and your own shop's front at every size (shop_1..8),
# redrawn to the art guide with the city-out kit. Each shop says what it sells with pictures, never words: loaves in the bakery's window and a
# pretzel over its door, the smith's open forge glowing and an anvil out front, bottles in the apothecary's window and herbs drying under
# its eaves, a dressed mannequin at the outfitter's, the guild's bell tower and banners, the Exchange's columns and gilt pediment, the
# tavern's golden hand. Cells keep their places and sizes; doors stay where the game expects them ("dx").
import random
from art92_cityout_kit import *

def base(w, h, seed):
    sc = SC(w, h, seed); return sc, h - 3

def emblem_card(sc, x, y, col='rarity_rare'):
    """A playing card standing upright, its face a gem of colour: the mark of a card trader (a picture, not a word)."""
    sc.box(x, y, x + 5, y + 7, 'ui_paper', 3); sc.box(x + 1, y + 1, x + 4, y + 6, col, 3); sc.px(x + 1, y + 1, col, 4)

def lamp_bracket(sc, x, y): lantern(sc, x, y)

def banner(sc, x, y, h, cloth='cloth_red', mark='gold'):
    """A cloth banner hung from a rod, swallowtailed at the foot, a gold device (a shield) on it."""
    sc.hline(x - 1, x + 7, y - 1, 'iron', 2)
    sc.box(x, y, x + 6, y + h, cloth, 3); sc.vline(x + 5, y, y + h, cloth, 2); sc.vline(x, y, y + h, cloth, 4)
    sc.px(x + 2, y + h, cloth, 3); sc.px(x + 3, y + h, cloth, 3)
    sc.clear(sc.rect(x + 2, y + h - 1, x + 4, y + h) & (sc.m >= 0)); sc.px(x, y + h, cloth, 3); sc.px(x + 5, y + h, cloth, 2)
    sc.box(x + 1, y + 3, x + 5, y + 7, mark, 4); sc.box(x + 2, y + 7, x + 4, y + 8, mark, 3); sc.px(x + 2, y + 4, mark, 5)

# ------------------------------------------------------------------------------------------------ the Heroes' Guild
def guild(w, h):
    sc, gy = base(w, h, 11); cx = w // 2
    x0, x1 = 6, w - 6; wt = gy - 58
    wall_stone(sc, x0, wt, x1, gy + 1, 'stone', st=3, seed=11, eave=2)
    plinth(sc, x0, x1, gy, 4, 'stone', 2)
    for bx in (x0, x0 + 28, x1 - 32, x1 - 4):                              # buttresses, lit on the left
        sc.box(bx, wt + 6, bx + 4, gy + 1, 'stone', 4); sc.vline(bx + 3, wt + 6, gy + 1, 'stone', 3); sc.box(bx - 1, wt + 4, bx + 5, wt + 7, 'stone', 4)
    rtop = wt - 34
    roof_front(sc, x0 - 4, x1 + 4, wt - 1, rtop, 'slate', 3, 'slate', 'hip', seed=12)
    # the bell tower in the middle of the roof: a stone stage, an open belfry with its bell, a slate spire and a gilt finial
    tx0, tx1 = cx - 11, cx + 11
    wall_stone(sc, tx0, rtop - 26, tx1, wt - 6, 'stone', st=3, seed=13, eave=0)
    sc.box(tx1 - 4, rtop - 26, tx1, wt - 6, 'stone', 2)
    sc.box(tx0 + 4, rtop - 22, tx1 - 4, rtop - 8, 'ink', 2)                 # the belfry opening, the bell in it
    sc.box(cx - 3, rtop - 18, cx + 3, rtop - 12, 'brass', 3); sc.box(cx - 4, rtop - 13, cx + 4, rtop - 11, 'brass', 4); sc.px(cx - 2, rtop - 17, 'brass', 5)
    sc.vline(cx, rtop - 22, rtop - 18, 'iron', 2)
    sc.box(tx0 - 2, rtop - 28, tx1 + 2, rtop - 25, 'stone', 4)
    spire = sc.poly([(tx0 - 2, rtop - 28), (cx, rtop - 56), (tx1 + 2, rtop - 28)])
    cover(sc, spire, 'slate', 3, 'slate', seed=14, marks=False); sc.shade(spire & (sc.xx >= cx), -1); sc.shade(spire & (sc.xx < cx - 4), 1)
    sc.vline(cx, rtop - 62, rtop - 55, 'gold', 3); sc.box(cx - 1, rtop - 64, cx + 2, rtop - 61, 'gold', 4)
    # the great door: arched, iron-studded, up three steps, a lantern each side
    dw = 20; dx = cx - dw // 2
    arch = sc.rect(dx - 4, gy - 34, dx + dw + 4, gy + 1) & ~(sc.ell(cx, gy - 30, 16, 6) ^ True) | sc.rect(dx - 4, gy - 30, dx + dw + 4, gy + 1)
    sc.fill(arch, 'stone', 4); sc.fill(sc.ell(cx, gy - 30, 14, 5) & (sc.yy < gy - 30), 'stone', 5)
    door(sc, dx, gy - 29, dw, 27, 'wood', 3, frame='stone', fst=2, arch=True, planks=True, step=None)
    sc.box(cx - 3, gy - 37, cx + 3, gy - 32, 'gold', 4); sc.box(cx - 2, gy - 32, cx + 2, gy - 31, 'gold', 3); sc.px(cx - 2, gy - 36, 'gold', 5)
    sc.vline(cx - 1, gy - 27, gy - 2, 'wood_dark', 1); sc.vline(cx, gy - 27, gy - 2, 'wood', 2)
    for (sx, sy) in ((dx + 2, gy - 22), (dx + dw - 3, gy - 22), (dx + 2, gy - 10), (dx + dw - 3, gy - 10)): sc.px(sx, sy, 'iron', 4)
    for k in range(3):
        sc.box(dx - 6 + k * 2, gy - 2 + k, dx + dw + 6 - k * 2, gy + 1, 'stone', 4 - (k % 2))
    lantern(sc, dx - 6, gy - 22); lantern(sc, dx + dw + 5, gy - 22)
    # banners either side of the door, tall arched windows down the front
    sc.box(x0, wt + 30, x1, wt + 32, 'stone', 4)                            # a string course between the floors
    for x in (12, 38, w - 47, w - 21):
        window(sc, x, wt + 8, 9, 16, frame='stone', fst=4, arch=True, sill='stone', cross=True)
        window(sc, x, gy - 25, 9, 16, frame='stone', fst=4, arch=True, sill='stone', cross=True)
    banner(sc, dx - 13, wt + 4, 24, 'cloth_red'); banner(sc, dx + dw + 7, wt + 4, 24, 'cloth_red')
    img, lit, boxes = finish(sc, shadow=(w / 2.0, gy + 1.5, w / 2.0 - 2, 2.4))
    return img, lit, {'glass': boxes, 'door': [0, -2]}

# ------------------------------------------------------------------------------------------------ the Exchange
def exchange(w, h):
    sc, gy = base(w, h, 21); cx = w // 2
    x0, x1 = 6, w - 6; wt = gy - 46
    wall_stone(sc, x0, wt, x1, gy + 1, 'marble', st=3, course=6, block=(12, 18), seed=21, eave=2, mortar=True)
    plinth(sc, x0, x1, gy, 4, 'stone', 3)
    rtop = wt - 30
    roof_front(sc, x0 - 3, x1 + 3, wt - 1, rtop, 'cloth_teal', 3, 'slate', 'hip', seed=22)          # a copper roof gone green
    sc.box(x0 - 3, wt - 2, x1 + 3, wt + 1, 'marble', 4); sc.hline(x0 - 3, x1 + 3, wt + 1, 'marble', 2)      # cornice
    # the portico: four columns under a pediment with a gilt card in it
    px0, px1 = cx - 30, cx + 30
    sc.box(px0, wt - 2, px1, wt + 4, 'marble', 4)
    ped = sc.poly([(px0 - 2, wt - 1), (cx, wt - 18), (px1 + 2, wt - 1)]); sc.fill(ped, 'marble', 3)
    for (x, y) in AK.line_pts(px0 - 3, wt - 1, cx, wt - 19): sc.px(x, y, 'marble', 4); sc.px(x, y + 1, 'marble', 4)
    for (x, y) in AK.line_pts(cx, wt - 19, px1 + 3, wt - 1): sc.px(x, y, 'marble', 2); sc.px(x, y + 1, 'marble', 3)
    emblem_card(sc, cx - 3, wt - 13, 'gold')
    sc.fill(sc.rect(px0, wt + 4, px1, gy - 2), 'marble', 1)                # the porch behind the columns, in shade
    sc.fill(sc.rect(px0, wt + 4, px1, wt + 8), 'stone', 2)
    for k, x in enumerate((px0 + 2, px0 + 18, px1 - 22, px1 - 6)):
        sc.box(x, wt + 4, x + 5, gy - 2, 'marble', 3); sc.box(x, wt + 4, x + 2, gy - 2, 'marble', 4); sc.vline(x + 4, wt + 4, gy - 2, 'marble', 2)
        sc.box(x - 1, wt + 4, x + 6, wt + 6, 'marble', 4); sc.box(x - 1, gy - 3, x + 6, gy - 1, 'marble', 4)
    door(sc, cx - 8, gy - 26, 16, 24, 'cloth_green', 2, frame='gold', fst=3, planks=False, panel=True, step=None)
    sc.box(cx - 8, gy - 30, cx + 8, gy - 27, 'gold', 3); sc.pane(cx - 6, gy - 30, cx + 6, gy - 27)
    for k in range(3): sc.box(px0 - 4 + k * 3, gy - 2 + k, px1 + 4 - k * 3, gy + 1, 'marble', 4 - (k % 2))
    for x in (12, 26, w - 36, w - 22):                                       # tall windows with gilt keystones
        window(sc, x, wt + 8, 8, 24, frame='marble', fst=4, arch=True, sill='marble', cross=False)
        sc.px(x + 3, wt + 6, 'gold', 4); sc.px(x + 4, wt + 6, 'gold', 4)
    lantern(sc, px0 - 5, gy - 26); lantern(sc, px1 + 4, gy - 26)
    img, lit, boxes = finish(sc, shadow=(w / 2.0, gy + 1.5, w / 2.0 - 2, 2.4))
    return img, lit, {'glass': boxes, 'door': [0, -2]}

# ------------------------------------------------------------------------------------------------ the Gilded Hand (tavern)
def tavern(w, h):
    sc, gy = base(w, h, 31); cx = w // 2
    x0, x1 = 5, w - 5; wt = gy - 50
    wall_stone(sc, x0, gy - 22, x1, gy + 1, 'stone_warm', st=3, seed=31, eave=0, mortar=True)
    wall_plaster(sc, x0 - 1, wt, x1 + 1, gy - 21, 'ui_paper', st=2)
    sc.box(x0 - 1, gy - 23, x1 + 1, gy - 21, 'wood_dark', 2)                 # the jetty beam
    for x in (x0 - 1, x0 + 19, x0 + 41, x1 - 43, x1 - 21, x1 - 1):
        sc.box(x, wt, x + 2, gy - 22, 'wood_dark', 2)
    sc.box(x0 - 1, wt + 12, x1 + 1, wt + 14, 'wood_dark', 2)
    for (a, b) in ((x0 + 3, x0 + 17), (x1 - 19, x1 - 5)):
        for (x, y) in AK.line_pts(a, gy - 24, b, wt + 14): sc.box(x, y, x + 2, y + 1, 'wood_dark', 2)
    plinth(sc, x0, x1, gy, 3, 'stone', 3)
    rtop = wt - 36
    roof_front(sc, x0 - 4, x1 + 4, wt - 1, rtop, 'clay', 3, 'tiles', 'gable', seed=32)
    cross_gable(sc, cx, wt, 17, 18, rtop + 8, 'ui_paper', 2, 'clay', 3, 'tiles')
    sc.box(cx - 1, wt - 16, cx + 1, wt + 1, 'wood_dark', 2)
    window(sc, cx - 9, wt - 11, 6, 8, frame='wood_dark', fst=2, sill=None); window(sc, cx + 3, wt - 11, 6, 8, frame='wood_dark', fst=2, sill=None)
    chimney(sc, x1 - 22, rtop - 6, 7, rtop + 10, 'stone', 3)
    smoke = (x1 - 19, rtop - 8)
    # ground floor: the door under a lamp, wide warm windows, barrels; upstairs: windows with boxes, a little balcony
    door(sc, cx - 7, gy - 20, 14, 20, 'wood', 3, frame='wood_dark', fst=1, planks=True, step='stone')
    lantern(sc, cx - 11, gy - 20); lantern(sc, cx + 10, gy - 20)
    for x in (10, 33, w - 49, w - 26):
        window(sc, x, gy - 17, 16, 11, frame='wood_dark', fst=2, sill='wood', cross=True)
    for x in (12, 36, w - 46, w - 22):
        window(sc, x, wt + 17, 10, 10, frame='wood_dark', fst=2, box=('petal_red', 'petal_yellow'), sill='wood')
    # the sign: a golden hand holding a card, on a board hung from an iron bracket
    sc.hline(x1 - 14, x1 + 2, gy - 41, 'iron', 2); sc.vline(x1 - 13, gy - 41, gy - 38, 'iron', 2)
    sc.box(x1 - 17, gy - 38, x1 - 4, gy - 27, 'wood_dark', 2); sc.box(x1 - 16, gy - 37, x1 - 5, gy - 28, 'wood', 3)
    sc.box(x1 - 13, gy - 35, x1 - 9, gy - 30, 'gold', 4); sc.box(x1 - 14, gy - 34, x1 - 13, gy - 31, 'gold', 3); sc.box(x1 - 9, gy - 36, x1 - 8, gy - 32, 'gold', 3)
    sc.px(x1 - 12, gy - 35, 'gold', 5)
    for (bx, by) in ((x0 + 2, gy - 8), (x0 + 9, gy - 8)):                    # barrels by the wall
        sc.box(bx, by, bx + 7, gy + 1, 'wood', 3); sc.box(bx + 5, by, bx + 7, gy + 1, 'wood', 2); sc.hline(bx, bx + 7, by + 2, 'iron', 2); sc.hline(bx, bx + 7, gy - 1, 'iron', 2)
    img, lit, boxes = finish(sc, shadow=(w / 2.0, gy + 1.5, w / 2.0 - 2, 2.4))
    return img, lit, {'glass': boxes, 'door': [0, -2], 'smoke': [smoke[0] - w // 2, smoke[1] - (h - 2)]}

# ------------------------------------------------------------------------------------------------ the bakery
def bakery(w, h):
    sc, gy = base(w, h, 41); cx = w // 2
    x0, x1 = 5, w - 5; wt = gy - 46
    wall_plaster(sc, x0, wt, x1, gy + 1, 'cloth_white', st=3)
    wall_brick(sc, x0, gy - 8, x1, gy + 1, 'clay', st=3, eave=0)
    sc.box(x0, gy - 9, x1, gy - 7, 'stone', 4)
    rtop = wt - 34
    roof_front(sc, x0 - 3, x1 + 3, wt - 1, rtop, 'slate', 3, 'slate', 'half', seed=42)
    # the bread oven's round brick chimney
    ch = chimney(sc, 14, rtop - 8, 9, rtop + 12, 'clay', 3); smoke = (18, rtop - 10)
    dx = cx + 25 - 6
    door(sc, dx, gy - 19, 12, 19, 'wood', 3, frame='wood_dark', fst=1, planks=False, glass=True)
    # the shop window full of loaves under a red and white awning
    wx0, wx1 = x0 + 5, dx - 7
    sc.box(wx0 - 1, gy - 22, wx1 + 1, gy - 7, 'wood', 2); sc.pane(wx0 + 1, gy - 20, wx1 - 1, gy - 9)
    for k in range(5):
        lx = wx0 + 3 + k * 9
        if lx + 6 > wx1 - 2: break
        sc.box(lx, gy - 13, lx + 6, gy - 10, 'wheat', 3); sc.hline(lx + 1, lx + 5, gy - 14, 'wheat', 4); sc.px(lx + 2, gy - 12, 'wheat', 2); sc.px(lx + 4, gy - 12, 'wheat', 2)
    sc.box(wx0 + 1, gy - 10, wx1 - 1, gy - 9, 'wood', 3)
    awning(sc, wx0 - 3, wx1 + 3, gy - 28, 6, 'cloth_red', 'cloth_white', 3)
    # a pretzel on a bracket over the door
    sc.hline(dx - 2, dx + 14, gy - 33, 'iron', 2)
    for (x, y) in ((dx + 3, gy - 31), (dx + 4, gy - 32), (dx + 5, gy - 32), (dx + 6, gy - 31), (dx + 7, gy - 32), (dx + 8, gy - 32), (dx + 9, gy - 31),
                   (dx + 3, gy - 30), (dx + 9, gy - 30), (dx + 4, gy - 29), (dx + 8, gy - 29), (dx + 5, gy - 28), (dx + 6, gy - 29), (dx + 7, gy - 28), (dx + 6, gy - 30)):
        sc.px(x, y, 'wheat', 3)
    sc.px(dx + 4, gy - 32, 'wheat', 4); sc.vline(dx + 6, gy - 33, gy - 31, 'iron', 2)
    for x in (12, cx - 5, w - 26): window(sc, x, wt + 9, 9, 11, frame='cloth_white', fst=4, shutters=('cloth_blue', 3), box=('petal_yellow', 'petal_red'))
    for k, sx in enumerate((dx + 14, dx + 19)):                               # flour sacks by the door
        sc.box(sx, gy - 7 + k, sx + 5, gy + 1, 'cloth_white', 2); sc.box(sx + 1, gy - 8 + k, sx + 4, gy - 6 + k, 'cloth_white', 3)
    img, lit, boxes = finish(sc, shadow=(w / 2.0, gy + 1.5, w / 2.0 - 2, 2.4))
    return img, lit, {'glass': boxes, 'smoke': [smoke[0] - w // 2, smoke[1] - (h - 2)]}

# ------------------------------------------------------------------------------------------------ the smithy
def smith(w, h):
    """Hammer & Tongs: a stone smithy under a big slate roof. The left bay stands open on the forge: a brick hearth glowing under its hood,
    the bellows beside it; the anvil, a quench trough and a grindstone stand out front; the great chimney rises from the hearth; a
    lean-to on the right keeps the coal and the bar iron."""
    sc, gy = base(w, h, 51); cx = w // 2
    x0, x1 = 5, w - 26; wt = gy - 44
    wall_stone(sc, x0, wt, x1, gy + 1, 'stone', st=3, seed=51, mortar=True)
    plinth(sc, x0, x1, gy, 3, 'stone', 2)
    rtop = wt - 36
    roof_front(sc, x0 - 3, x1 + 3, wt - 1, rtop, 'slate', 3, 'slate', 'gable', seed=52)
    # the open bay: a timber lintel on two stone piers, the dark forge inside, the hearth glowing (a light: drawn bright)
    fx0, fx1 = x0 + 6, x0 + 52
    sc.box(fx0 - 3, gy - 30, fx1 + 3, gy - 26, 'wood_dark', 2); sc.hline(fx0 - 3, fx1 + 3, gy - 30, 'wood_dark', 3)
    sc.box(fx0, gy - 26, fx1, gy + 1, 'ink', 2)
    sc.box(fx0, gy - 26, fx1, gy - 22, 'ink', 1)
    hx0, hx1 = fx0 + 10, fx0 + 32                                          # the hearth: brick, its fire, the hood over it
    sc.box(hx0, gy - 10, hx1, gy + 1, 'clay', 2); sc.hline(hx0, hx1, gy - 10, 'clay', 3)
    sc.box(hx0 + 3, gy - 9, hx1 - 3, gy - 5, 'fire', 3); sc.box(hx0 + 6, gy - 8, hx1 - 6, gy - 6, 'fire', 5); sc.box(hx0 + 9, gy - 9, hx1 - 9, gy - 8, 'fire', 4)
    sc.glow[sc.rect(hx0 + 3, gy - 9, hx1 - 3, gy - 5)] = 4
    hood = sc.poly([(hx0 - 2, gy - 12), (hx0 + 6, gy - 25), (hx1 - 6, gy - 25), (hx1 + 2, gy - 12)]); sc.fill(hood, 'stone', 2); sc.fill(hood & (sc.xx < hx0 + 8), 'stone', 3)
    sc.box(hx0 - 2, gy - 13, hx1 + 2, gy - 11, 'stone', 4)
    sc.shade(sc.rect(fx0, gy - 12, hx0, gy) & (sc.m == sc.mat('ink')), 1); sc.shade(sc.rect(hx1, gy - 12, fx1, gy) & (sc.m == sc.mat('ink')), 1)      # the fire lights the floor
    bx = hx1 + 3                                                            # the bellows
    sc.box(bx, gy - 7, bx + 10, gy - 3, 'leather', 3); sc.hline(bx, bx + 10, gy - 7, 'leather', 4); sc.box(bx + 10, gy - 6, bx + 13, gy - 4, 'wood', 3)
    for (x, y) in ((fx0 + 3, gy - 21), (fx0 + 5, gy - 21), (fx0 + 7, gy - 21)): sc.vline(x, y, y + 8, 'iron', 3)      # tools on the back wall
    sc.box(fx0 + 2, gy - 22, fx0 + 9, gy - 21, 'wood', 2)
    # the anvil, the quench trough, the grindstone, out front on the right of the bay
    ax = fx1 + 6
    sc.box(ax, gy - 8, ax + 11, gy - 6, 'iron', 3); sc.hline(ax - 2, ax + 11, gy - 8, 'iron', 4); sc.box(ax + 11, gy - 8, ax + 13, gy - 7, 'iron', 3)
    sc.box(ax + 4, gy - 6, ax + 8, gy - 2, 'iron', 2); sc.box(ax + 1, gy - 2, ax + 11, gy + 1, 'wood', 2)
    tx = x1 - 14
    sc.box(tx, gy - 6, tx + 11, gy + 1, 'wood', 2); sc.box(tx + 1, gy - 6, tx + 10, gy - 4, 'water', 3); sc.hline(tx, tx + 11, gy - 6, 'wood', 3)
    # a horseshoe on a board over the bay
    sc.box(cx - 30, gy - 40, cx - 18, gy - 32, 'wood', 3)
    for (x, y) in ((0, 0), (0, 1), (0, 2), (1, 3), (2, 4), (3, 4), (4, 4), (5, 3), (6, 2), (6, 1), (6, 0)): sc.px(cx - 27 + x, gy - 39 + y, 'steel', 4)
    # the big chimney from the hearth up through the roof, a window upstairs
    chimney(sc, hx0 + 6, rtop - 12, 10, rtop + 14, 'stone', 3)
    window(sc, x1 - 22, wt + 6, 9, 10, frame='stone', fst=4, sill='stone'); window(sc, x0 + 6, wt + 6, 9, 10, frame='stone', fst=4, sill='stone')
    # the lean-to on the right: coal and bar iron under a shed roof on posts
    sx0, sx1 = x1 + 1, w - 4
    shed = sc.poly([(sx0 - 1, gy - 34), (sx1 + 1, gy - 26), (sx1 + 1, gy - 23), (sx0 - 1, gy - 31)]); cover(sc, shed, 'wood_dark', 3, 'shingle', seed=53, marks=False)
    for x in (sx0, sx1 - 2): sc.box(x, gy - 26 + (3 if x > sx0 else 0), x + 2, gy + 1, 'wood', 2)
    sc.box(sx0 + 3, gy - 9, sx1 - 3, gy + 1, 'coal', 2); sc.box(sx0 + 5, gy - 11, sx1 - 5, gy - 9, 'coal', 3); sc.px(sx0 + 7, gy - 10, 'coal', 4)
    for k in range(3): sc.hline(sx0 + 3, sx1 - 3, gy - 16 - k * 2, 'iron', 3)
    img, lit, boxes = finish(sc, shadow=(w / 2.0, gy + 1.5, w / 2.0 - 2, 2.4))
    return img, lit, {'glass': boxes, 'smoke': [hx0 + 11 - w // 2, rtop - 14 - (h - 2)], 'light': [[(hx0 + hx1) // 2 - w // 2, gy - 7 - (h - 2), 'hearth']]}

# ------------------------------------------------------------------------------------------------ the apothecary
def apoth(w, h):
    sc, gy = base(w, h, 61); cx = w // 2
    x0, x1 = 5, w - 5; wt = gy - 72
    wall_plaster(sc, x0, wt, x1, gy + 1, 'cloth_green', st=4)
    for x in (x0, x1 - 2, cx - 1): sc.box(x, wt, x + 2, gy - 2, 'wood_dark', 2)
    for y in (gy - 24, gy - 48): sc.box(x0, y, x1, y + 2, 'wood_dark', 2)
    plinth(sc, x0, x1, gy, 3, 'stone', 3)
    rtop = wt - 30
    roof_front(sc, x0 - 3, x1 + 3, wt - 1, rtop, 'cloth_teal', 2, 'slate', 'hip', seed=62)
    # a little lantern-cupola on the ridge, glazed, green copper cap
    sc.box(cx - 6, rtop - 14, cx + 6, rtop + 2, 'wood_dark', 2); sc.pane(cx - 4, rtop - 11, cx + 4, rtop - 1)
    cup = sc.poly([(cx - 8, rtop - 13), (cx, rtop - 24), (cx + 8, rtop - 13)]); sc.fill(cup & (sc.xx < cx), 'cloth_teal', 4); sc.fill(cup & (sc.xx >= cx), 'cloth_teal', 2)
    sc.vline(cx, rtop - 28, rtop - 23, 'brass', 4)
    dx = cx + 25 - 5
    door(sc, dx - 4, gy - 19, 10, 19, 'cloth_purple', 3, frame='wood_dark', fst=1, planks=False, glass=True)
    # the shop window: shelves of coloured bottles
    wx0, wx1 = x0 + 4, dx - 8
    sc.box(wx0 - 1, gy - 20, wx1 + 1, gy - 4, 'wood_dark', 2); sc.pane(wx0, gy - 19, wx1, gy - 5)
    for row in range(2):
        yb = gy - 12 + row * 6
        sc.hline(wx0, wx1, yb + 1, 'wood', 3)
        for k, c in enumerate(['magic_green', 'magic_red', 'magic_blue', 'magic_violet', 'magic_gold', 'magic_teal']):
            bx = wx0 + 2 + k * 5 + row * 2
            if bx + 3 > wx1: break
            sc.box(bx, yb - 3, bx + 3, yb + 1, c, 3); sc.px(bx + 1, yb - 4, c, 3); sc.px(bx, yb - 3, c, 4)
    for y in (wt + 6, gy - 44):
        window(sc, 11, y, 8, 12, frame='cloth_white', fst=3, box=('petal_violet', 'petal_white')); window(sc, w - 21, y, 8, 12, frame='cloth_white', fst=3, box=('petal_violet', 'petal_white'))
    # bundles of herbs drying under the eave
    for x in range(x0 + 4, x1 - 4, 6):
        sc.vline(x + 1, wt + 2, wt + 4, 'wood_dark', 1); sc.box(x, wt + 4, x + 3, wt + 8, 'leaf', 3); sc.px(x + 1, wt + 8, 'leaf', 2)
    # a mortar and pestle on a hanging board
    sc.hline(x1 - 3, x1 + 2, gy - 29, 'iron', 2)
    sc.box(x1 - 8, gy - 28, x1 + 1, gy - 20, 'wood', 3); sc.box(x1 - 6, gy - 25, x1 - 1, gy - 22, 'stone', 4); sc.line(x1 - 3, gy - 27, x1 - 2, gy - 24, 'wood_dark', 2)
    ch = chimney(sc, x1 - 14, rtop - 4, 6, rtop + 8, 'stone', 3)
    img, lit, boxes = finish(sc, shadow=(w / 2.0, gy + 1.5, w / 2.0 - 2, 2.4))
    return img, lit, {'glass': boxes, 'smoke': [x1 - 11 - w // 2, rtop - 6 - (h - 2)]}

# ------------------------------------------------------------------------------------------------ the outfitter
def outfit(w, h):
    sc, gy = base(w, h, 71); cx = w // 2
    x0, x1 = 5, w - 5; wt = gy - 46
    wall_boards(sc, x0, wt, x1, gy + 1, 'cloth_white', st=3, board=4)
    plinth(sc, x0, x1, gy, 3, 'stone', 3)
    rtop = wt - 34
    roof_front(sc, x0 - 3, x1 + 3, wt - 1, rtop, 'cloth_purple', 2, 'shingle', 'gable', seed=72)
    dormer(sc, cx - 14, wt - 8, 13, 13, 'cloth_purple', 2, 'cloth_white', 3, 'cloth_white', 4)
    dx = cx + 29 - 5
    door(sc, dx - 4, gy - 19, 10, 19, 'cloth_teal', 3, frame='cloth_white', fst=4, planks=False, panel=True)
    # the shop window: a dressed figure on a stand, bolts of cloth
    wx0, wx1 = x0 + 4, dx - 9
    sc.box(wx0 - 1, gy - 21, wx1 + 1, gy - 4, 'wood_dark', 2); sc.pane(wx0, gy - 20, wx1, gy - 5)
    mx = wx0 + 10
    sc.box(mx - 1, gy - 19, mx + 2, gy - 17, 'wood_light', 3)                 # the form's head-knob
    sc.box(mx - 3, gy - 17, mx + 4, gy - 10, 'cloth_red', 3); sc.vline(mx - 3, gy - 17, gy - 10, 'cloth_red', 4); sc.box(mx - 2, gy - 10, mx + 3, gy - 7, 'cloth_navy', 3)
    sc.vline(mx, gy - 7, gy - 5, 'wood_dark', 2)
    for k, c in enumerate(('cloth_teal', 'cloth_yellow', 'cloth_purple', 'cloth_green')):
        bx = mx + 8 + k * 6
        if bx + 4 > wx1 - 1: break
        sc.box(bx, gy - 13, bx + 4, gy - 5, c, 3); sc.vline(bx, gy - 13, gy - 5, c, 4)
    awning(sc, wx0 - 3, wx1 + 3, gy - 27, 6, 'cloth_purple', 'cloth_white', 3)
    for x in (12, w - 24): window(sc, x, wt + 9, 9, 12, frame='cloth_white', fst=4, shutters=('cloth_purple', 3))
    # a pair of shears on a board by the door
    sc.box(dx + 8, gy - 30, dx + 16, gy - 22, 'wood', 3)
    sc.line(dx + 9, gy - 29, dx + 14, gy - 24, 'steel', 4); sc.line(dx + 14, gy - 29, dx + 9, gy - 24, 'steel', 3)
    sc.box(dx + 9, gy - 25, dx + 11, gy - 23, 'brass', 3); sc.box(dx + 13, gy - 25, dx + 15, gy - 23, 'brass', 3)
    ch = chimney(sc, x1 - 16, rtop - 4, 6, rtop + 8, 'clay', 3)
    img, lit, boxes = finish(sc, shadow=(w / 2.0, gy + 1.5, w / 2.0 - 2, 2.4))
    return img, lit, {'glass': boxes, 'smoke': [x1 - 13 - w // 2, rtop - 6 - (h - 2)]}

# ------------------------------------------------------------------------------------------------ Vellum & Vane (the rival)
def rival(w, h):
    sc, gy = base(w, h, 81); cx = w // 2
    x0, x1 = 5, w - 5; wt = gy - 46
    wall_brick(sc, x0, wt, x1, gy + 1, 'clay', st=3)
    sc.box(x0, gy - 22, x1, gy + 1, 'cloth_navy', 2); sc.hline(x0, x1, gy - 22, 'cloth_navy', 3)      # a painted shopfront, navy and gold
    sc.box(x0, gy - 24, x1, gy - 22, 'gold', 3)
    plinth(sc, x0, x1, gy, 3, 'stone', 3)
    rtop = wt - 30
    roof_front(sc, x0 - 3, x1 + 3, wt - 1, rtop, 'slate', 2, 'slate', 'gable', seed=82)
    # the big sign board: a fan of cards
    bx0, bx1 = cx - 26, cx + 26
    sc.box(bx0, wt - 4, bx1, wt + 12, 'gold', 3); sc.box(bx0 + 2, wt - 2, bx1 - 2, wt + 10, 'cloth_navy', 2)
    for k, c in enumerate(('rarity_rare', 'rarity_epic', 'rarity_mythic', 'rarity_uncommon')):
        emblem_card(sc, cx - 13 + k * 7, wt - 1 + abs(k - 1.5) * 1, c)
    door(sc, cx - 6, gy - 19, 12, 19, 'cloth_red', 3, frame='gold', fst=3, planks=False, glass=True)
    for x in (10, w - 38):                                                  # windows full of posters and packs
        sc.box(x - 1, gy - 19, x + 29, gy - 4, 'gold', 3); sc.pane(x, gy - 18, x + 28, gy - 5)
        for k, c in enumerate(('cloth_red', 'cloth_yellow', 'cloth_blue', 'cloth_green')):
            sc.box(x + 2 + k * 7, gy - 15, x + 7 + k * 7, gy - 7, c, 3); sc.hline(x + 2 + k * 7, x + 7 + k * 7, gy - 15, c, 4)
    for x in (14, cx - 5, w - 24): window(sc, x, wt + 15, 9, 10, frame='cloth_white', fst=4)
    # bunting along the front
    for x in range(x0 + 1, x1 - 2, 4):
        c = ('cloth_red', 'cloth_yellow', 'cloth_blue', 'cloth_green')[(x // 4) % 4]
        sc.px(x, gy - 26, c, 3); sc.px(x + 1, gy - 26, c, 3); sc.px(x + 1, gy - 25, c, 3)
    sc.hline(x0, x1, gy - 27, 'wood_dark', 1)
    img, lit, boxes = finish(sc, shadow=(w / 2.0, gy + 1.5, w / 2.0 - 2, 2.4))
    return img, lit, {'glass': boxes, 'door': [0, -2]}

# ------------------------------------------------------------------------------------------------ the two stalls
def stall(w, h, kind):
    sc, gy = base(w, h, 91 if kind == 'market' else 92)
    x0, x1 = 3, w - 3
    a, b = ('cloth_green', 'cloth_white') if kind == 'market' else ('cloth_brown', 'cloth_yellow')
    for x in (x0 + 1, x1 - 3): sc.box(x, 8, x + 2, gy + 1, 'wood', 2); sc.vline(x, 8, gy + 1, 'wood', 3)
    # the canopy: a striped roof seen from above, scalloped front edge
    can = sc.rect(x0 - 1, 2, x1 + 1, 12)
    for x in range(x0 - 1, x1 + 1):
        ramp = a if ((x - x0) // 5) % 2 == 0 else b
        sc.vline(x, 2, 11, ramp, 3); sc.vline(x, 9, 11, ramp, 2)
        if (x - x0) % 5 in (1, 2, 3): sc.px(x, 12, ramp, 2)
    sc.hline(x0 - 1, x1 + 1, 2, a, 4)
    # the counter and its goods
    sc.box(x0 + 2, gy - 12, x1 - 2, gy + 1, 'wood', 3); sc.box(x0 + 2, gy - 12, x1 - 2, gy - 10, 'wood', 4)
    for x in range(x0 + 5, x1 - 4, 5): sc.vline(x, gy - 10, gy + 1, 'wood', 2)
    if kind == 'market':
        goods = [('berry', 3), ('leaf', 4), ('wheat', 3), ('petal_yellow', 3), ('cloth_red', 3), ('leaf', 3)]
        for k, (g, st) in enumerate(goods):                                 # crates of apples, cabbages, loaves, lemons
            cx0 = x0 + 4 + k * 11
            if cx0 + 9 > x1 - 3: break
            sc.box(cx0, gy - 17, cx0 + 9, gy - 12, 'wood_light', 2)
            for j in range(4): sc.box(cx0 + 1 + j * 2, gy - 19 + (j % 2), cx0 + 3 + j * 2, gy - 17 + (j % 2), g, st)
        for sx in (x0 - 1, x1 - 6):
            sc.box(sx, gy - 7, sx + 6, gy + 1, 'cloth_white', 2); sc.box(sx + 1, gy - 8, sx + 5, gy - 6, 'cloth_white', 3)
    else:
        for k, c in enumerate(('leather', 'cloth_red', 'cloth_navy', 'fur_fox')):      # 1.10.0: a row of boots on the counter, a lit lamp, laces hung up
            bx = x0 + 5 + k * 13; sc.box(bx, gy - 20, bx + 5, gy - 14, c, 3); sc.vline(bx, gy - 20, gy - 14, c, 4); sc.box(bx, gy - 15, bx + 9, gy - 12, c, 3); sc.hline(bx, bx + 9, gy - 13, 'wood_dark', 1); sc.hline(bx, bx + 5, gy - 20, 'fur_cream', 4)
        for k, c in enumerate(('cloth_red', 'gold', 'cloth_teal')): sc.vline(x1 - 12 + k * 3, 13, 19 + k % 2, c, 3)
        sc.box(x1 - 9, gy - 7, x1 + 1, gy + 1, 'wood_light', 2); sc.hline(x1 - 9, x1 + 1, gy - 7, 'wood_light', 4); sc.box(x1 - 7, gy - 10, x1 - 2, gy - 7, 'leather', 3)
    img, lit, boxes = finish(sc, shadow=(w / 2.0, gy + 1.5, w / 2.0 - 2, 2.2))
    return img, lit, {'glass': []}

# ------------------------------------------------------------------------------------------------ your own shop, as it grows
GLASS_ROWS = 23          # the shop window and doorway the game draws over the ground floor (ShopFront.FacadeFront): rows above the foot

def shop(w, h, lv):
    """The shop's front on the square, as it grows: 1-2 a narrow shop (never shown now: kept for older saves), 3 a timber-framed card
    shop, 4 a brick shop with an oriel window, 5 the shop and the house next door made one, 6 a warehouse with a loading door and hoist,
    7 a card works under saw-tooth roofs, 8 the grand emporium with its clock tower. The ground floor's glass front and doorway are drawn
    over this by the game, so the ground floor here is only the wall and fascia they sit in; the sign hangs on the right."""
    sc, gy = base(w, h, 100 + lv); cx = w // 2
    x0, x1 = 4, w - 4; gz = gy - GLASS_ROWS + 1                           # gz: the top of the ground floor's glass
    meta = {}
    def fascia(a=x0, b=x1, ramp='wood_dark'):
        sc.box(a, gz - 4, b, gz, ramp, 2); sc.hline(a, b, gz - 4, ramp, 3); sc.box(a, gz, b, gy + 1, 'stone', 3)
    if lv <= 3:
        top = gz - 4 - (22 if lv == 3 else 14)
        wall_plaster(sc, x0, top, x1, gz, 'ui_paper', st=2)
        for x in range(x0, x1 - 1, 16): sc.box(x, top, x + 2, gz - 4, 'wood_dark', 2)
        sc.box(x1 - 2, top, x1, gz - 4, 'wood_dark', 2)
        fascia()
        rtop = max(8, top - 30)
        roof_front(sc, x0 - 3, x1 + 3, top - 1, rtop, 'clay', 3, 'tiles', 'gable', seed=100 + lv)
        if lv == 3:
            cross_gable(sc, cx, top, 19, 20, rtop + 6, 'ui_paper', 2, 'clay', 3, 'tiles')
            sc.box(cx - 1, top - 18, cx + 1, top + 1, 'wood_dark', 2)
            round_window(sc, cx, top - 8, 4, 'cloth_white', 4)
            for x in (x0 + 14, x1 - 14): dormer(sc, x, top - 6, 11, 12, 'clay', 3, 'ui_paper', 2, 'cloth_white', 4)
            for x in (x0 + 8, cx - 24, cx + 16, x1 - 16): window(sc, x, top + 5, 8, 11, frame='cloth_white', fst=4, box=('petal_red', 'petal_yellow'))
            chimney(sc, x1 - 30, rtop - 5, 6, rtop + 8, 'clay', 3); meta['smoke'] = [x1 - 27 - w // 2, rtop - 7 - (h - 2)]
        else:
            for x in (x0 + 8, x1 - 16): window(sc, x, top + 3, 8, 9, frame='cloth_white', fst=4, sill='stone')
    elif lv == 4:                                                           # brick with stone quoins, an oriel over the door, three dormers
        top = gz - 4 - 24
        wall_brick(sc, x0, top, x1, gz, 'clay', st=3); quoins(sc, x0, top, gz - 4, 'stone_warm', 4); quoins(sc, x1 - 4, top, gz - 4, 'stone_warm', 4)
        fascia(); cornice(sc, x0, x1, top - 1, 'stone_warm', 4)
        rtop = max(8, top - 32)
        roof_front(sc, x0 - 3, x1 + 3, top - 2, rtop, 'slate', 3, 'slate', 'hip', seed=104)
        for x in (cx - 30, cx, cx + 30): dormer(sc, x, top - 7, 11, 12, 'slate', 3, 'cloth_white', 3, 'cloth_white', 4)
        oriel(sc, cx, top + 5, 22, 13, 'wood_dark', 'slate', 3)
        for x in (x0 + 10, cx - 30, cx + 22, x1 - 18): window(sc, x, top + 6, 8, 11, frame='cloth_white', fst=4, sill='stone_warm')
        chimney(sc, x0 + 16, rtop - 6, 7, rtop + 8, 'clay', 3); chimney(sc, x1 - 23, rtop - 6, 7, rtop + 8, 'clay', 3)
        meta['smoke'] = [x0 + 19 - w // 2, rtop - 8 - (h - 2)]
    elif lv == 5:                                                           # the shop and the house next door made one: two fronts, one sign band
        top = gz - 4 - 40; mid = cx + 6
        wall_plaster(sc, x0, top + 4, mid, gz, 'ui_paper', st=2)
        for x in (x0, x0 + 20, x0 + 44, mid - 2): sc.box(x, top + 4, x + 2, gz - 4, 'wood_dark', 2)
        sc.box(x0, top + 22, mid, top + 24, 'wood_dark', 2)
        wall_brick(sc, mid, top, x1, gz, 'clay', st=3); quoins(sc, x1 - 4, top, gz - 4, 'stone', 4)
        fascia(ramp='cloth_navy'); sc.box(x0, gz - 5, x1, gz - 4, 'gold', 3)
        rtop_l = top + 4 - 34
        roof_front(sc, x0 - 3, mid + 1, top + 3, rtop_l, 'clay', 3, 'tiles', 'gable', seed=105)
        cross_gable(sc, (x0 + mid) // 2, top + 4, 16, 18, rtop_l + 6, 'ui_paper', 2, 'clay', 3, 'tiles')
        round_window(sc, (x0 + mid) // 2, top - 5, 3, 'cloth_white', 4)
        rtop_r = top - 28
        roof_front(sc, mid - 1, x1 + 3, top - 1, rtop_r, 'slate', 3, 'slate', 'hip', seed=106)
        cornice(sc, mid, x1, top - 1, 'stone', 4)
        for x in (x0 + 7, x0 + 30, x0 + 53):
            for y in (top + 8, top + 27): window(sc, x, y, 8, 11, frame='cloth_white', fst=4, box=('petal_red', 'petal_yellow') if y > top + 20 else None)
        for x in (mid + 10, mid + 30, mid + 50):
            if x + 8 > x1 - 6: continue
            for y in (top + 6, top + 25): window(sc, x, y, 8, 13, frame='cloth_white', fst=4, sill='stone', arch=True)
        chimney(sc, x1 - 24, rtop_r - 6, 7, rtop_r + 9, 'clay', 3); chimney(sc, x0 + 12, rtop_l - 5, 6, rtop_l + 8, 'clay', 3)
        meta['smoke'] = [x1 - 21 - w // 2, rtop_r - 8 - (h - 2)]
    elif lv == 6:                                                           # a warehouse: brick on a stone base, a loading door high up under a gable with its hoist
        top = gz - 4 - 44
        wall_brick(sc, x0, top, x1, gz, 'clay', st=3)
        for y in (top + 21, top + 22): sc.hline(x0, x1, y, 'stone_warm', 4)
        quoins(sc, x0, top, gz - 4, 'stone_warm', 4); quoins(sc, x1 - 4, top, gz - 4, 'stone_warm', 4)
        fascia(ramp='cloth_green'); cornice(sc, x0, x1, top - 1, 'stone_warm', 4)
        rtop = max(10, top - 30)
        roof_front(sc, x0 - 3, x1 + 3, top - 2, rtop, 'cloth_teal', 3, 'slate', 'gable', seed=107)
        cross_gable(sc, cx, top - 1, 22, 24, rtop + 4, 'clay', 3, 'cloth_teal', 3, 'slate', barge='stone_warm')
        sc.box(cx - 8, top - 14, cx + 8, top + 18, 'wood_dark', 1); sc.box(cx - 7, top - 13, cx + 7, top + 18, 'wood', 3)      # the loading doors
        sc.vline(cx, top - 13, top + 18, 'wood', 2)
        for yy in (top - 6, top + 6): sc.hline(cx - 7, cx + 7, yy, 'wood', 2)
        sc.box(cx - 2, top - 24, cx + 2, top - 20, 'wood_dark', 2); sc.box(cx - 1, top - 24, cx + 14, top - 22, 'wood_dark', 3)    # hoist beam, rope, hook
        sc.vline(cx + 12, top - 22, top - 8, 'straw', 2); sc.box(cx + 11, top - 8, cx + 14, top - 6, 'iron', 3)
        for x in (x0 + 8, x0 + 26, x0 + 44, x1 - 52, x1 - 34, x1 - 16):
            if abs(x + 4 - cx) < 16: continue
            window(sc, x, top + 4, 8, 13, frame='stone_warm', fst=4, sill='stone_warm', arch=True)
            window(sc, x, top + 26, 8, 13, frame='stone_warm', fst=4, sill='stone_warm', arch=True)
        lantern(sc, cx - 12, top + 22); lantern(sc, cx + 11, top + 22)
        chimney(sc, x0 + 18, rtop - 6, 7, rtop + 9, 'clay', 3); meta['smoke'] = [x0 + 21 - w // 2, rtop - 8 - (h - 2)]
    elif lv == 7:                                                           # the card works: saw-tooth north lights behind a stepped parapet, two tall stacks, a clock
        top = gz - 4 - 48
        wall_brick(sc, x0, top, x1, gz, 'clay', st=3)
        fascia(ramp='cloth_navy'); sc.box(x0, gz - 5, x1, gz - 4, 'gold', 3)
        n = 5; seg = (x1 - x0 + 4) // n                                     # the saw-tooth roofs seen over the parapet, standing on the roof behind it
        for k in range(n):
            a = x0 - 2 + k * seg
            tooth = sc.poly([(a, top), (a, top - 40), (a + seg, top)]); cover(sc, tooth, 'slate', 3, 'slate', seed=k, marks=False)
            g = sc.rect(a, top - 39, a + 3, top); sc.fill(g, 'water', 2); sc.glass[g] = True
            sc.vline(a + 3, top - 39, top, 'iron', 2)
        for k, x in enumerate((x0 + 12, x1 - 22)):                          # two tall stacks, down to the roof behind the parapet
            chimney(sc, x, 4 + k * 3, 8, top, 'clay', 3)
            for yy in range(10 + k * 3, top - 10, 8): sc.hline(x - 1, x + 9, yy, 'stone_warm', 4)
        meta['smoke'] = [x0 + 16 - w // 2, 2 - (h - 2)]
        par = sc.poly([(x0 - 1, top + 2), (x0 - 1, top - 6), (cx - 30, top - 6), (cx - 30, top - 12), (cx - 12, top - 12), (cx - 12, top - 18), (cx + 12, top - 18),
                       (cx + 12, top - 12), (cx + 30, top - 12), (cx + 30, top - 6), (x1 + 1, top - 6), (x1 + 1, top + 2)])
        keep = (sc.m.copy(), sc.s.copy(), sc.glass.copy())                  # the stepped parapet in front of them: brick only inside its outline
        wall_brick(sc, x0 - 1, top - 18, x1 + 1, top + 2, 'clay', st=3, eave=0)
        out = sc.rect(x0 - 1, top - 18, x1 + 1, top + 2) & ~par
        sc.m[out] = keep[0][out]; sc.s[out] = keep[1][out]; sc.glass[out] = keep[2][out]
        for (a, b, y) in ((x0 - 1, cx - 30, top - 7), (cx - 30, cx - 12, top - 13), (cx - 12, cx + 12, top - 19), (cx + 12, cx + 30, top - 13), (cx + 30, x1 + 1, top - 7)):
            sc.box(a, y, b, y + 2, 'stone_warm', 4)
        clock(sc, cx, top - 9, 5, 'gold')
        for x in range(x0 + 8, x1 - 12, 20):
            if abs(x + 5 - cx) < 12: continue
            window(sc, x, top + 6, 10, 16, frame='stone_warm', fst=4, sill='stone_warm', arch=True)
            window(sc, x, top + 30, 10, 12, frame='stone_warm', fst=4, sill='stone_warm')
        sc.box(cx - 10, top + 4, cx + 10, top + 44, 'stone_warm', 3); sc.box(cx - 8, top + 6, cx + 8, top + 42, 'clay', 2)
        for yy in (top + 8, top + 26): window(sc, cx - 5, yy, 10, 14, frame='gold', fst=3, sill=None, arch=True)
    else:                                                                   # the grand emporium: pavilions under mansards, a clock tower and dome over the middle
        top = gz - 4 - 52
        wall_stone(sc, x0, top, x1, gz, 'stone_warm', st=4, seed=88, mortar=True)
        fascia(ramp='cloth_navy'); sc.box(x0, gz - 5, x1, gz - 4, 'gold', 4)
        cornice(sc, x0, x1, top - 1, 'stone_warm', 5)
        pw = 40
        for (a, b) in ((x0, x0 + pw), (x1 - pw, x1)):                       # the two end pavilions, a storey higher, under mansards
            wall_stone(sc, a, top - 18, b, top, 'stone_warm', st=4, seed=a, eave=0, mortar=True); cornice(sc, a, b, top - 19, 'stone_warm', 5)
            mansard(sc, a - 1, b + 1, top - 19, 22, 'cloth_navy', 3, 'slate', seed=a, windows=2)
            quoins(sc, a, top - 18, gz - 4, 'marble', 3); quoins(sc, b - 4, top - 18, gz - 4, 'marble', 3)
            flag(sc, (a + b) // 2, top - 58, 'cloth_red', 18)
        roof_front(sc, x0 + pw - 1, x1 - pw + 1, top - 2, top - 22, 'cloth_navy', 3, 'slate', 'gable', seed=89)
        tx0, tx1 = cx - 14, cx + 14                                         # the clock tower
        wall_stone(sc, tx0, top - 36, tx1, top + 2, 'stone_warm', st=4, seed=90, eave=0, mortar=True); quoins(sc, tx0, top - 36, top, 'marble', 3); quoins(sc, tx1 - 4, top - 36, top, 'marble', 3)
        cornice(sc, tx0, tx1, top - 37, 'stone_warm', 5)
        clock(sc, cx, top - 24, 7, 'gold')
        dome = sc.ell(cx, top - 38, 14, 12) & (sc.yy <= top - 38)
        cover(sc, dome, 'cloth_teal', 3, 'slate', seed=91, marks=False); sc.shade(dome & (sc.xx >= cx + 4), -1); sc.shade(dome & (sc.xx < cx - 6) & (sc.yy < top - 42), 1)
        for k in range(-12, 13, 6): sc.vline(cx + k, top - 46 + abs(k) // 2, top - 38, 'cloth_teal', 2)
        sc.vline(cx, top - 56, top - 49, 'gold', 4); sc.box(cx - 1, top - 58, cx + 2, top - 55, 'gold', 4)
        for (a, b) in ((x0, x0 + pw), (x1 - pw, x1)):
            for x in (a + 8, b - 16):
                window(sc, x, top - 14, 8, 11, frame='marble', fst=3, sill='stone_warm', arch=True)
        for x in range(x0 + 8, x1 - 10, 18):
            if abs(x + 4 - cx) < 16: continue
            window(sc, x, top + 6, 8, 14, frame='marble', fst=3, sill='stone_warm', arch=True)
            window(sc, x, top + 30, 8, 12, frame='marble', fst=3, sill='stone_warm')
        for yy in (top + 8, top + 28): window(sc, cx - 6, yy, 12, 14, frame='gold', fst=3, sill=None, arch=True)
    img, lit, boxes = finish(sc, shadow=(w / 2.0, gy + 1.5, w / 2.0 - 2, 2.4))
    meta['glass'] = boxes
    return img, lit, meta

# ------------------------------------------------------------------------------------------------ the Champions' Hall (1.2.0)
def arena(w, h):
    """The tournament hall: the biggest front in town. A long marble hall under a red roof, a tall pavilion in the middle with a gilt cup in
    its pediment and a round window under it, a great double door up five steps between columns, the two colors of the Ring (blue and red)
    hung in long banners either side, and a flag at each end of the roof."""
    sc, gy = base(w, h, 71); cx = w // 2
    x0, x1 = 6, w - 6; wt = gy - 56
    wall_stone(sc, x0, wt, x1, gy + 1, 'marble', st=3, course=6, block=(12, 18), seed=71, eave=2, mortar=True)
    plinth(sc, x0, x1, gy, 5, 'stone', 3)
    rtop = wt - 30
    roof_front(sc, x0 - 3, x1 + 3, wt - 1, rtop, 'cloth_red', 3, 'tiles', 'hip', seed=72)
    cornice(sc, x0 - 3, x1 + 3, wt - 2, 'marble', 4)
    quoins(sc, x0, wt + 2, gy - 4, 'marble', 4); quoins(sc, x1 - 4, wt + 2, gy - 4, 'marble', 4)
    # the pavilion: taller than the wings, a pediment with the cup in it, a round window under that
    px0, px1 = cx - 34, cx + 34; pt = wt - 22
    wall_stone(sc, px0, pt, px1, gy + 1, 'marble', st=4, course=6, block=(12, 18), seed=73, eave=0, mortar=True)
    sc.box(px1 - 5, pt, px1, gy - 4, 'marble', 2)
    cornice(sc, px0 - 3, px1 + 3, pt - 2, 'marble', 4)
    ped = sc.poly([(px0 - 4, pt - 2), (cx, pt - 28), (px1 + 4, pt - 2)]); sc.fill(ped, 'marble', 3)
    for (x, y) in AK.line_pts(px0 - 5, pt - 2, cx, pt - 29): sc.px(x, y, 'marble', 5); sc.px(x, y + 1, 'marble', 4)
    for (x, y) in AK.line_pts(cx, pt - 29, px1 + 5, pt - 2): sc.px(x, y, 'marble', 2); sc.px(x, y + 1, 'marble', 3)
    sc.box(cx - 4, pt - 19, cx + 4, pt - 13, 'gold', 4); sc.box(cx - 3, pt - 13, cx + 3, pt - 11, 'gold', 3)                # the cup: bowl,
    sc.box(cx - 1, pt - 11, cx + 1, pt - 8, 'gold', 3); sc.box(cx - 3, pt - 8, cx + 3, pt - 6, 'gold', 4)                   # stem and foot,
    sc.px(cx - 6, pt - 18, 'gold', 4); sc.px(cx - 6, pt - 17, 'gold', 3); sc.px(cx - 5, pt - 16, 'gold', 3)                 # and its two handles
    sc.px(cx + 6, pt - 18, 'gold', 3); sc.px(cx + 6, pt - 17, 'gold', 2); sc.px(cx + 5, pt - 16, 'gold', 2); sc.px(cx - 3, pt - 18, 'gold', 5)
    sc.vline(cx, pt - 40, pt - 29, 'iron', 3); flag(sc, cx + 1, pt - 40, 'gold', 12)
    round_window(sc, cx, pt + 12, 7, frame='gold', fst=4)
    # the porch: four columns, the great door between the middle two, five steps up to it
    for k, x in enumerate((px0 + 3, px0 + 18, px1 - 23, px1 - 8)):
        sc.box(x, pt + 24, x + 5, gy - 4, 'marble', 4); sc.box(x, pt + 24, x + 2, gy - 4, 'marble', 5); sc.vline(x + 5, pt + 24, gy - 4, 'marble', 2)
        sc.box(x - 1, pt + 22, x + 6, pt + 25, 'marble', 5); sc.box(x - 1, gy - 6, x + 6, gy - 4, 'marble', 5)
    sc.box(px0, pt + 19, px1, pt + 22, 'marble', 5); sc.hline(px0, px1, pt + 22, 'marble', 2)
    dw = 22; dx = cx - dw // 2
    door(sc, dx, gy - 36, dw, 32, 'cloth_blue', 2, frame='gold', fst=3, arch=True, planks=False, panel=True, step=None)
    sc.vline(cx - 1, gy - 32, gy - 5, 'cloth_blue', 1); sc.vline(cx, gy - 32, gy - 5, 'cloth_blue', 3)
    sc.px(cx - 3, gy - 18, 'gold', 5); sc.px(cx + 2, gy - 18, 'gold', 5)
    for k in range(5): sc.box(dx - 16 + k * 3, gy - 4 + k, dx + dw + 16 - k * 3, gy + 1, 'marble', 5 - (k % 2))
    lantern(sc, dx - 7, gy - 30); lantern(sc, dx + dw + 6, gy - 30)
    # the wings: tall arched windows, and the Ring's two colors in long banners
    for x in (14, 30, w - 38, w - 22):
        window(sc, x, wt + 10, 9, 28, frame='marble', fst=4, arch=True, sill='marble', cross=True)
        sc.px(x + 4, wt + 8, 'gold', 4); sc.px(x + 5, wt + 8, 'gold', 4)
    banner(sc, 43, wt + 6, 32, 'cloth_blue'); banner(sc, w - 50, wt + 6, 32, 'cloth_red')
    banner(sc, px0 + 9, pt + 4, 16, 'cloth_blue'); banner(sc, px1 - 16, pt + 4, 16, 'cloth_red')
    for fx_, cl in ((x0 + 6, 'cloth_blue'), (x1 - 8, 'cloth_red')):
        sc.vline(fx_, rtop - 16, rtop + 4, 'iron', 3); flag(sc, fx_ + 1, rtop - 16, cl, 10)
    img, lit, boxes = finish(sc, shadow=(w / 2.0, gy + 1.5, w / 2.0 - 2, 2.4))
    return img, lit, {'glass': boxes, 'door': [0, -2]}

CELLS = ['city2_guild', 'city2_exchange', 'city2_tavern', 'city2_bakery', 'city2_smith', 'city2_apoth', 'city2_outfit', 'city2_rival', 'city2_arena',
         'npc_stall2_market', 'npc_stall2_stable'] + ['shop_%d' % k for k in range(1, 9)]

def build(cell, w, h):
    if cell.startswith('shop_'): return shop(w, h, int(cell.split('_')[1]))
    if cell.startswith('npc_stall2_'): return stall(w, h, cell.split('_')[-1])
    return {'city2_guild': guild, 'city2_exchange': exchange, 'city2_tavern': tavern, 'city2_bakery': bakery, 'city2_smith': smith,
            'city2_apoth': apoth, 'city2_outfit': outfit, 'city2_rival': rival, 'city2_arena': arena}[cell](w, h)

if __name__ == '__main__':
    import sys
    from art92_cityout_atlas import install
    install(CELLS, build, sheet_name='cityout_shops', only=sys.argv[1:] or None, new={'city2_arena': (184, 150, 11, 5)})      # 1.2.0: the Champions' Hall is a new cell
