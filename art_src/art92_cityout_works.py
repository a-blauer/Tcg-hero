# 0.92.0: the six properties on Mill Row (works_<state>_<lot>), each its own building, in each of the seven states the street sees it in:
# for sale (boarded up, a board on a post, weeds at the wall), bought and empty (repaired, shut), and made into a Gathering Company
# (crates, sacks and a hand cart), a Paper Mill (racks of sheets drying, bales of pulp), an Ink Works (vats and a smoking stack), an
# Essence Cultivator (glass jars of essence glowing violet) or a Pack Plant (cases of card packs and a chute). Drawn to the art guide
# with the city-out kit. Every cell keeps its place and size.
import random
from art92_cityout_kit import *

LOTS = ('tannery', 'shed', 'barn', 'store', 'yard', 'works')
STATES = ('sale', 'empty', 'gather', 'paper', 'ink', 'print', 'pack')

def lot_building(lot, w, h, state):
    """The building itself, the same in every state; returns (sc, gy, x0, x1, wt, door_x, windows)."""
    seed = 500 + LOTS.index(lot); sc = SC(w, h, seed); gy = h - 3; cx = w // 2
    x0, x1 = 5, w - 5; wins = []
    if lot == 'tannery':                                                   # a long, low stone house with a louvered drying loft on top
        wt = gy - 22; wall_stone(sc, x0, wt, x1, gy + 1, 'stone_warm', st=3, seed=seed, mortar=True); plinth(sc, x0, x1, gy, 3, 'stone', 2)
        sc.box(x0 + 6, wt - 8, x1 - 6, wt, 'wood', 2)
        for x in range(x0 + 7, x1 - 7, 3): sc.vline(x, wt - 7, wt, 'wood', 3)
        rtop = max(4, wt - 22); roof_front(sc, x0 - 3, x1 + 3, wt - 8, rtop, 'clay', 2, 'tiles', 'gable', seed=seed)
        wins = [(x0 + 6, gy - 15), (x1 - 15, gy - 15)]
    elif lot == 'shed':                                                    # a tall plank boat shed, its gable to the street, big double doors
        wt = gy - 30; wall_boards(sc, x0 + 4, wt, x1 - 4, gy + 1, 'wood', st=3, board=4); plinth(sc, x0 + 4, x1 - 4, gy, 2, 'stone', 2)
        tri = sc.poly([(x0 + 1, wt + 1), (cx, wt - 26), (x1 - 1, wt + 1)]); sc.fill(tri, 'wood', 3)
        for y in range(wt - 22, wt, 4): sc.shade(tri & (sc.yy == y), -1)
        for k in (0, 1):
            for (x, y) in AK.line_pts(x0 - 1, wt + 2 - k, cx, wt - 28 - k): sc.px(x, y, 'wood_dark', 3 - k)
            for (x, y) in AK.line_pts(cx, wt - 28 - k, x1 + 1, wt + 2 - k): sc.px(x, y, 'wood_dark', 2 - k)
        round_window(sc, cx, wt - 11, 3, 'wood_light', 3)
        wins = [(x0 + 7, wt + 4), (x1 - 15, wt + 4)]
    elif lot == 'barn':                                                    # a red barn under a gambrel roof, a hayloft door in the gable
        wt = gy - 26; wall_boards(sc, x0 + 2, wt, x1 - 2, gy + 1, 'cloth_red', st=2, board=5); plinth(sc, x0 + 2, x1 - 2, gy, 2, 'stone', 2)
        sc.box(x0 + 2, wt, x0 + 4, gy + 1, 'cloth_white', 3); sc.box(x1 - 4, wt, x1 - 2, gy + 1, 'cloth_white', 3)
        gam = sc.poly([(x0 - 2, wt + 1), (x0 + 6, wt - 16), (cx - 8, wt - 30), (cx + 8, wt - 30), (x1 - 6, wt - 16), (x1 + 2, wt + 1)])
        sc.fill(gam, 'cloth_red', 2); sc.fill(gam & (sc.yy < wt - 16), 'cloth_red', 3)
        for k in (0, 1):
            for seg in (((x0 - 3, wt + 1), (x0 + 5, wt - 16)), ((x0 + 5, wt - 16), (cx - 8, wt - 30)), ((cx - 8, wt - 30), (cx + 8, wt - 30)), ((cx + 8, wt - 30), (x1 - 5, wt - 16)), ((x1 - 5, wt - 16), (x1 + 3, wt + 1))):
                for (x, y) in AK.line_pts(seg[0][0], seg[0][1] - k, seg[1][0], seg[1][1] - k): sc.px(x, y, 'wood_dark', 3 - k)
        sc.box(cx - 6, wt - 20, cx + 6, wt - 6, 'cloth_white', 3); sc.box(cx - 5, wt - 19, cx + 5, wt - 7, 'wood_dark', 2)
        sc.line(cx - 5, wt - 19, cx + 4, wt - 8, 'cloth_white', 3)
        wins = [(x0 + 8, gy - 17), (x1 - 16, gy - 17)]
    elif lot == 'store':                                                   # a two-storey brick warehouse with a hoist and a loading door upstairs
        wt = gy - 44; wall_brick(sc, x0, wt, x1, gy + 1, 'clay', st=3); quoins(sc, x0, wt, gy - 2, 'stone_warm', 4); quoins(sc, x1 - 4, wt, gy - 2, 'stone_warm', 4)
        plinth(sc, x0, x1, gy, 3, 'stone', 2); cornice(sc, x0, x1, wt - 1, 'stone_warm', 4)
        rtop = max(5, wt - 24); roof_front(sc, x0 - 3, x1 + 3, wt - 2, rtop, 'slate', 3, 'slate', 'hip', seed=seed)
        sc.box(cx - 6, wt + 4, cx + 6, wt + 20, 'wood_dark', 1); sc.box(cx - 5, wt + 5, cx + 5, wt + 20, 'wood', 3); sc.vline(cx, wt + 5, wt + 20, 'wood', 2)
        sc.box(cx - 1, wt - 6, cx + 12, wt - 4, 'wood_dark', 3); sc.vline(cx + 10, wt - 4, wt + 8, 'straw', 2); sc.box(cx + 9, wt + 8, cx + 12, wt + 10, 'iron', 3)
        wins = [(x0 + 7, wt + 6), (x1 - 15, wt + 6), (x0 + 7, gy - 17), (x1 - 15, gy - 17)]
    elif lot == 'yard':                                                    # the cooper's: a low workshop behind a yard wall with its gate
        wt = gy - 24; wall_plaster(sc, x0 + 6, wt, x1 - 6, gy - 8, 'cloth_white', st=3)
        rtop = max(4, wt - 20); roof_front(sc, x0 + 3, x1 - 3, wt - 1, rtop, 'clay', 3, 'tiles', 'hip', seed=seed)
        wall_stone(sc, x0, gy - 10, x1, gy + 1, 'stone', st=3, course=5, seed=seed, eave=0, mortar=True)
        sc.box(x0 - 1, gy - 12, x1 + 1, gy - 10, 'stone', 4)
        wins = [(x0 + 10, wt + 4), (x1 - 18, wt + 4)]
    else:                                                                  # 'works': a tall brick works, arched windows, a big stack
        wt = gy - 46; wall_brick(sc, x0 + 4, wt, x1, gy + 1, 'clay', st=3); plinth(sc, x0 + 4, x1, gy, 3, 'stone', 2)
        rtop = max(14, wt - 24); roof_front(sc, x0 + 1, x1 + 3, wt - 1, rtop, 'slate', 3, 'slate', 'gable', seed=seed)
        sc.box(x0, 6, x0 + 8, gy + 1, 'clay', 3); sc.box(x0 + 6, 6, x0 + 8, gy + 1, 'clay', 2)
        for yy in range(10, gy, 9): sc.hline(x0 - 1, x0 + 9, yy, 'stone_warm', 4)
        sc.box(x0 - 1, 3, x0 + 9, 6, 'stone', 4); sc.box(x0 + 1, 4, x0 + 7, 5, 'ink', 2)
        wins = [(x0 + 14, wt + 6), (cx + 2, wt + 6), (x1 - 14, wt + 6), (x0 + 14, gy - 18), (x1 - 14, gy - 18)]
    return sc, gy, x0, x1, wt, cx, wins

def works(cell, w, h):
    _, state, lot = cell.split('_')
    sc, gy, x0, x1, wt, cx, wins = lot_building(lot, w, h, state)
    sale = state == 'sale'
    # the door: big double doors for the sheds and barn, a plain door for the rest
    big = lot in ('shed', 'barn', 'yard')
    dw = 18 if big else 10; dh = 18 if big else 16
    if sale:
        door(sc, cx - dw // 2, gy - dh, dw, dh, 'wood_dark', 2, frame='wood_dark', fst=1, planks=True, knob=False)
        for k in (0, 1): sc.line(cx - dw // 2 - 1, gy - dh + 3 + k * 7, cx + dw // 2, gy - dh + 7 + k * 7, 'wood', 3)      # boarded across
    else:
        door(sc, cx - dw // 2, gy - dh, dw, dh, 'wood' if lot != 'barn' else 'cloth_red', 3, frame='wood_dark', fst=1, planks=True)
        if big: sc.vline(cx, gy - dh, gy, 'wood_dark', 1)
        if big and lot != 'yard': sc.line(cx - dw // 2, gy - dh, cx - 1, gy - 1, 'cloth_white' if lot == 'barn' else 'wood', 3)
    for (x, y) in wins:
        if sale:                                                           # boarded windows
            sc.box(x - 1, y - 1, x + 9, y + 10, 'wood_dark', 1); sc.box(x, y, x + 8, y + 9, 'ink', 2)
            for k in range(3): sc.box(x - 1, y + 1 + k * 3, x + 9, y + 3 + k * 3, 'wood', 3 - (k % 2))
        else: window(sc, x, y, 8, 9, frame='cloth_white' if lot not in ('barn',) else 'cloth_white', fst=3, sill='stone')
    if sale:
        # the board on its post: a gold coin painted on it (for sale)
        px = x1 - 8
        sc.vline(px + 3, gy - 18, gy + 1, 'wood', 2); sc.box(px - 3, gy - 22, px + 10, gy - 13, 'wood_light', 2); sc.box(px - 2, gy - 21, px + 9, gy - 14, 'ui_paper', 3)
        sc.fill(sc.ell(px + 3.5, gy - 17.5, 2.6, 2.6), 'gold', 4); sc.px(px + 3, gy - 18, 'gold', 5)
        for (x, ln) in ((x0 + 1, 4), (x0 + 3, 6), (x0 + 12, 5), (x1 - 14, 4), (cx - 12, 5)):      # weeds at the foot of the wall
            sc.box(x, gy - ln + 1, x + 2, gy + 1, 'leaf', 3); sc.px(x, gy - ln, 'leaf', 4)
    elif state == 'gather':                                                # crates, sacks and a hand cart
        for k in range(3): sc.box(x0 + 1 + k * 7, gy - 7, x0 + 7 + k * 7, gy + 1, 'wood_light', 2 + (k % 2)); sc.hline(x0 + 1 + k * 7, x0 + 7 + k * 7, gy - 7, 'wood_light', 4)
        sc.box(x0 + 4, gy - 13, x0 + 10, gy - 7, 'wood_light', 3)
        for k in range(2): sc.box(x1 - 13 + k * 6, gy - 7, x1 - 8 + k * 6, gy + 1, 'cloth_brown', 3); sc.box(x1 - 12 + k * 6, gy - 8, x1 - 9 + k * 6, gy - 7, 'cloth_brown', 4)
    elif state == 'paper':                                                 # a rack of sheets drying, bales of pulp
        rx0 = x0 + 1; sc.box(rx0, gy - 18, rx0 + 2, gy + 1, 'wood', 2); sc.box(rx0 + 16, gy - 18, rx0 + 18, gy + 1, 'wood', 2); sc.hline(rx0, rx0 + 18, gy - 18, 'wood', 3)
        for k in range(4): sc.box(rx0 + 3 + k * 4, gy - 17, rx0 + 6 + k * 4, gy - 10, 'ui_paper', 3 + (k % 2))
        for k in range(2): sc.box(x1 - 14 + k * 7, gy - 6, x1 - 8 + k * 7, gy + 1, 'ui_paper', 2); sc.hline(x1 - 14 + k * 7, x1 - 8 + k * 7, gy - 3, 'straw', 2)
    elif state == 'ink':                                                   # two vats of ink and a stack smoking
        for k, ink in enumerate(('cloth_navy', 'cloth_purple')):
            vx = x0 + 1 + k * 10; sc.box(vx, gy - 9, vx + 9, gy + 1, 'wood', 2); sc.hline(vx, vx + 9, gy - 6, 'iron', 2); sc.hline(vx, vx + 9, gy - 2, 'iron', 2)
            sc.box(vx + 1, gy - 10, vx + 8, gy - 8, ink, 3)
        sc.box(x1 - 9, gy - 8, x1 - 1, gy + 1, 'cloth_navy', 2); sc.box(x1 - 8, gy - 9, x1 - 2, gy - 8, 'cloth_navy', 3)
    elif state == 'print':                                                 # glass jars of essence, glowing (light sources: drawn bright)
        for k in range(3):
            jx = x0 + 1 + k * 7
            sc.box(jx, gy - 9, jx + 6, gy + 1, 'ice', 3); sc.box(jx + 1, gy - 7, jx + 5, gy, 'magic_violet', 3); sc.box(jx + 2, gy - 6, jx + 4, gy - 3, 'magic_violet', 4)
            sc.box(jx + 1, gy - 10, jx + 5, gy - 9, 'brass', 3)
            sc.glow[sc.rect(jx + 1, gy - 7, jx + 5, gy)] = 4
        sc.box(x1 - 10, gy - 12, x1 - 2, gy + 1, 'wood', 2); sc.box(x1 - 9, gy - 11, x1 - 3, gy - 8, 'magic_violet', 3)
    elif state == 'pack':                                                  # cases of card packs and a chute from the loft
        for k in range(3):
            sc.box(x0 + 1 + k * 7, gy - 8, x0 + 7 + k * 7, gy + 1, 'wood_light', 2)
            for j, c in enumerate(('cloth_red', 'cloth_blue', 'cloth_yellow')): sc.box(x0 + 2 + k * 7 + j * 2 - (1 if j == 2 else 0), gy - 10, x0 + 3 + k * 7 + j * 2, gy - 8, c, 3)
        sc.line(x1 - 12, gy - 20, x1 - 3, gy - 6, 'iron', 3); sc.line(x1 - 11, gy - 20, x1 - 2, gy - 6, 'iron', 2)
        sc.box(x1 - 6, gy - 6, x1, gy + 1, 'wood_light', 2); sc.box(x1 - 5, gy - 8, x1 - 3, gy - 6, 'cloth_red', 3)
    meta = {'door': [0, -2]}
    if state in ('ink', 'print') or lot == 'works':
        if lot == 'works': meta['smoke'] = [x0 + 4 - w // 2, 2 - (h - 2)]
    keep = (lambda mm, k: False) if (sale or state == 'empty') else (lambda mm, k: True)
    img, lit, boxes = finish(sc, shadow=(w / 2.0, gy + 1.5, w / 2.0 - 2, 2.2), glow_keep=keep)
    meta['glass'] = boxes
    if state == 'print': meta['light'] = [[x0 + 11 - w // 2, gy - 5 - (h - 2), 'magic']]
    return img, lit, meta

CELLS = ['works_%s_%s' % (s, l) for s in STATES for l in LOTS]

if __name__ == '__main__':
    import sys
    from art92_cityout_atlas import install
    install(CELLS, works, sheet_name='cityout_works', only=sys.argv[1:] or None)
