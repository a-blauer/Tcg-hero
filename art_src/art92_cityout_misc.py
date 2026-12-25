# 0.92.0: the rest of the city's outside, drawn to the art guide with the city-out kit: the Grand Card Hall at each of its five looks
# (assets/world/grand_hall_0..4.png: the lot, the foundations, the walls in scaffolding, the hall, the hall with its dome), the blimp dock
# and Champions' Isle's arena (atlas cells), the blimp itself (assets/ui/blimp.png), the notice boards, your shop front's pieces
# (assets/world/storefront_*.png) and four shop signs, one for each sign you can buy (new cells storefront_sign_0..3 in the city-out band
# of buildings.png). Pictures only, never words.
import os, random
from art92_cityout_kit import *
from art92_cityout_atlas import install, SHEETS
from art92_cityout_shops import banner, emblem_card

def save_file(rel, img, rows, items, kind='sprite', parts=1):
    img.save(P(rel)); r = report(img, PAL, kind, os.path.basename(rel), parts=parts); rows.append(r); print(report_line(r)); items.append((os.path.basename(rel), img))

# ------------------------------------------------------------------------------------------------ the Grand Card Hall
def hall(stage):
    w, h = 132, 144; sc = SC(w, h, 700 + stage); gy = 141; cx = w // 2
    x0, x1 = 6, w - 6
    def fence():
        for x in range(x0, x1 + 1, 8): sc.box(x, gy - 9, x + 2, gy + 1, 'wood', 3); sc.px(x, gy - 10, 'wood', 4)
        sc.box(x0, gy - 7, x1 + 2, gy - 5, 'wood', 3); sc.box(x0, gy - 3, x1 + 2, gy - 1, 'wood', 2)
    def blocks(x, n):
        for k in range(n):
            bx = x + (k % 3) * 7 - (k // 3) * 3; by = gy - 5 - (k // 3) * 5
            sc.box(bx, by, bx + 7, by + 5, 'marble', 3); sc.hline(bx, bx + 7, by, 'marble', 4); sc.vline(bx + 6, by, by + 5, 'marble', 2)
    def podium(top):
        sc.box(x0, top, x1, gy + 1, 'marble', 3); sc.hline(x0, x1, top, 'marble', 4)
        for k in range(4): sc.box(cx - 30 - k * 3, gy - 3 + k, cx + 30 + k * 3, gy - 2 + k, 'marble', 4 - (k % 2)); sc.hline(cx - 30 - k * 3, cx + 30 + k * 3, gy - 2 + k, 'marble', 2)
    if stage == 0:                                                         # the lot: fenced, a board showing what will stand here, stakes and a pile of stone
        sc.box(x0 + 2, gy - 16, x1 - 2, gy - 9, 'grass_meadow', 4)
        for (x, y) in ((x0 + 10, gy - 14), (x1 - 20, gy - 15), (cx + 8, gy - 13)): sc.box(x, y, x + 6, y + 2, 'grass_meadow', 5)
        bx0, bx1 = cx - 26, cx + 26
        for x in (bx0 + 4, bx1 - 6): sc.box(x, gy - 34, x + 2, gy - 4, 'wood', 2)
        sc.box(bx0, gy - 52, bx1, gy - 28, 'wood_dark', 2); sc.box(bx0 + 2, gy - 50, bx1 - 2, gy - 30, 'cloth_navy', 2)
        sc.box(cx - 12, gy - 40, cx + 12, gy - 33, 'gold', 3); sc.fill(sc.ell(cx, gy - 40, 8, 6) & (sc.yy <= gy - 40), 'gold', 4)
        for x in range(cx - 10, cx + 11, 4): sc.vline(x, gy - 39, gy - 34, 'cloth_navy', 3)
        sc.vline(cx, gy - 48, gy - 45, 'gold', 4)
        for (x, c) in ((x0 + 14, 'cloth_red'), (x1 - 16, 'cloth_red'), (cx - 40, 'cloth_yellow')):
            sc.vline(x, gy - 14, gy - 4, 'wood_light', 3); sc.box(x + 1, gy - 14, x + 4, gy - 12, c, 3)
        blocks(x1 - 30, 4)
        fence()
    elif stage == 1:                                                       # foundations: the podium and steps laid, the first courses of the walls, column bases, stone and a crane
        podium(gy - 16)
        px0 = cx - 26                                                      # the wings' walls, two courses up on the left and one and a half on the right, stepped where the masons stopped
        for (a, b, top, sd) in ((x0 + 4, px0 - 2, gy - 30, 711), (cx + 28, x1 - 4, gy - 23, 712), (x1 - 22, x1 - 4, gy - 30, 713)):
            wall_stone(sc, a, top, b, gy - 16, 'marble', st=3, course=7, block=(10, 16), seed=sd, eave=0, mortar=True)
            sc.hline(a, b - 1, top, 'marble', 4); sc.vline(b - 1, top, gy - 17, 'marble', 2)
        for k in range(6):                                                 # the portico's six column bases, four with a first drum on them
            x = px0 + 1 + k * 10
            sc.box(x - 1, gy - 19, x + 6, gy - 16, 'marble', 4); sc.hline(x - 1, x + 6, gy - 17, 'marble', 2)
            if k in (0, 1, 3, 4):
                sc.box(x, gy - 27, x + 5, gy - 19, 'marble', 3); sc.box(x, gy - 27, x + 2, gy - 19, 'marble', 4); sc.vline(x + 4, gy - 27, gy - 19, 'marble', 2)
                sc.hline(x, x + 5, gy - 27, 'marble', 5)
        blocks(x0 + 6, 5); blocks(cx + 30, 2)
        sc.box(cx - 7, gy - 19, cx + 7, gy - 16, 'wood', 3); sc.hline(cx - 7, cx + 7, gy - 19, 'wood', 4); sc.vline(cx + 6, gy - 19, gy - 16, 'wood', 2)     # a stack of planks where the door will be
        cx2 = x1 - 14                                                      # a timber crane
        sc.box(cx2, gy - 80, cx2 + 3, gy - 16, 'wood_dark', 3); sc.box(cx2 - 40, gy - 82, cx2 + 6, gy - 79, 'wood_dark', 3)
        for k in range(cx2 - 38, cx2, 6): sc.line(k, gy - 79, k + 5, gy - 82, 'wood_dark', 2)
        sc.vline(cx2 - 34, gy - 79, gy - 52, 'straw', 2); sc.box(cx2 - 38, gy - 52, cx2 - 30, gy - 46, 'marble', 3)
        for x in (x0 + 2, x1 - 4): sc.box(x, gy - 42, x + 2, gy - 16, 'wood', 3)
        sc.box(x0 + 2, gy - 42, x0 + 30, gy - 40, 'wood', 3)
    else:
        podium(gy - 16)
        wt = gy - 72                                                       # the hall's walls: two storeys of marble, a portico of six columns
        wall_stone(sc, x0 + 4, wt, x1 - 4, gy - 16, 'marble', st=3, course=7, block=(14, 22), seed=701, eave=0, mortar=True)
        for x in (x0 + 4, x1 - 8): quoins(sc, x, wt, gy - 16, 'marble', 4)
        for x in (x0 + 12, x0 + 26, x1 - 34, x1 - 20):                    # tall arched windows in the wings
            window(sc, x, wt + 8, 8, 20, frame='marble', fst=4, arch=True, sill='marble', cross=True)
            window(sc, x, wt + 36, 8, 14, frame='marble', fst=4, arch=True, sill='marble', cross=True)
        px0, px1 = cx - 26, cx + 26
        sc.fill(sc.rect(px0, wt + 10, px1, gy - 16), 'marble', 1)          # the porch behind the columns, in shade
        door(sc, cx - 8, gy - 44, 16, 28, 'cloth_navy', 3, frame='gold', fst=3, planks=False, panel=True, step=None, arch=True)
        for k in range(6):
            x = px0 + 1 + k * 10
            sc.box(x, wt + 10, x + 5, gy - 16, 'marble', 3); sc.box(x, wt + 10, x + 2, gy - 16, 'marble', 4); sc.vline(x + 4, wt + 10, gy - 16, 'marble', 2)
            sc.box(x - 1, wt + 10, x + 6, wt + 12, 'marble', 4); sc.box(x - 1, gy - 18, x + 6, gy - 16, 'marble', 4)
        if stage == 2:                                                     # walls up to the cornice, in scaffolding; a block going up
            sc.clear(sc.rect(0, 0, w, wt + 6) & (sc.m >= 0))
            for x in range(x0 + 2, x1, 12): sc.box(x, wt - 8, x + 2, gy - 16, 'wood', 3)
            for y in (wt - 6, wt + 18, wt + 40): sc.box(x0 + 2, y, x1, y + 2, 'wood_light', 3); sc.hline(x0 + 2, x1, y, 'wood_light', 4)
            for x in range(x0 + 2, x1 - 12, 24): sc.line(x + 2, wt + 40, x + 14, wt + 18, 'wood', 2)
            sc.box(cx + 30, 16, cx + 33, wt - 6, 'wood_dark', 3); sc.box(cx - 10, 14, cx + 36, 17, 'wood_dark', 3)
            sc.vline(cx - 6, 17, wt - 18, 'straw', 2); sc.box(cx - 10, wt - 18, cx - 2, wt - 12, 'marble', 3)
            blocks(x0 + 2, 3)
        else:
            cornice(sc, x0 + 4, x1 - 4, wt - 2, 'marble', 4)
            ped = sc.poly([(px0 - 4, wt + 1), (cx, wt - 20), (px1 + 4, wt + 1)]); sc.fill(ped, 'marble', 3)
            for (x, y) in AK.line_pts(px0 - 5, wt + 1, cx, wt - 21): sc.px(x, y, 'marble', 4); sc.px(x, y + 1, 'marble', 4)
            for (x, y) in AK.line_pts(cx, wt - 21, px1 + 5, wt + 1): sc.px(x, y, 'marble', 2); sc.px(x, y + 1, 'marble', 2)
            sc.box(cx - 4, wt - 12, cx + 4, wt - 3, 'gold', 3); sc.box(cx - 3, wt - 11, cx + 3, wt - 4, 'cloth_navy', 2); sc.box(cx - 2, wt - 10, cx + 2, wt - 5, 'gold', 4)
            for x in range(x0 + 6, x1 - 6, 6):                             # a balustrade along the roof
                if abs(x - cx) < 30: continue
                sc.box(x, wt - 8, x + 2, wt - 2, 'marble', 3)
            sc.box(x0 + 4, wt - 10, px0 - 6, wt - 8, 'marble', 4); sc.box(px1 + 6, wt - 10, x1 - 4, wt - 8, 'marble', 4)
            for x in (px0 - 10, px1 + 6): banner(sc, x, wt + 12, 26, 'cloth_red')
            lantern(sc, cx - 13, gy - 40); lantern(sc, cx + 12, gy - 40)
            if stage == 4:                                                 # the dome on its drum, gilt ribs and a lantern; statues and flags
                sc.box(cx - 22, wt - 30, cx + 22, wt - 18, 'marble', 3); sc.hline(cx - 22, cx + 22, wt - 30, 'marble', 4)
                for x in range(cx - 18, cx + 18, 8): sc.box(x, wt - 27, x + 3, wt - 20, 'water', 2); sc.glass[sc.rect(x, wt - 27, x + 3, wt - 20)] = True
                dome = sc.ell(cx, wt - 30, 24, 22) & (sc.yy <= wt - 30)
                cover(sc, dome, 'cloth_teal', 3, 'slate', seed=9, marks=False)
                sc.shade(dome & (sc.xx >= cx + 8), -1); sc.shade(dome & (sc.xx < cx - 10) & (sc.yy < wt - 40), 1)
                for k in (-16, -8, 0, 8, 16):
                    for yy in range(wt - 51 + abs(k) // 2, wt - 30): sc.px(cx + k + int((k / 24.0) * (wt - 30 - yy) * 0.3), yy, 'gold', 3)
                sc.box(cx - 4, wt - 60, cx + 4, wt - 51, 'marble', 3); sc.box(cx - 2, wt - 58, cx + 2, wt - 53, 'light_warm', 1)
                sc.vline(cx, wt - 68, wt - 60, 'gold', 4); sc.box(cx - 2, wt - 70, cx + 3, wt - 67, 'gold', 5)
                for x in (x0 + 8, x1 - 12):
                    sc.box(x, wt - 20, x + 4, wt - 10, 'marble', 4); sc.box(x - 1, wt - 24, x + 5, wt - 20, 'marble', 3); sc.px(x + 1, wt - 25, 'marble', 4)
                    flag(sc, x + 2, wt - 46, 'cloth_red', 22)
    fr = finish(sc, shadow=(w / 2.0, gy + 1.5, w / 2.0 - 3, 2.2))
    return fr[0], fr[1], fr[2]

# ------------------------------------------------------------------------------------------------ the blimp
def blimp_body(sc, x0, y0, L, H, fins=True):
    """A small airship seen side on: the envelope in red and cream gores, lit along its top, its tail fins, the gondola under it."""
    cx = x0 + L / 2.0; cy = y0 + H / 2.0
    env = sc.ell(cx, cy, L / 2.0, H / 2.0)
    sc.fill(env, 'cloth_white', 3)
    for k in range(-3, 4):                                                  # the gores, as bands down the envelope
        if k % 2: sc.fill(env & (np.abs(sc.xx - (cx + k * L / 7.0)) < L / 14.0), 'cloth_red', 3)
    sc.shade(env & (sc.yy >= cy + H * 0.18), -1); sc.shade(env & (sc.yy < cy - H * 0.28) & (sc.xx < cx + L * 0.2), 1)
    sc.fill(env & (np.abs(sc.yy - cy) < 1.0), 'gold', 3)
    if fins:
        tx = int(x0 + L * 0.06)
        for f in (sc.poly([(tx + 8, cy - 2), (tx - 3, cy - H / 2.0 - 3), (tx + 1, cy - 2)]), sc.poly([(tx + 8, cy + 2), (tx - 3, cy + H / 2.0 + 3), (tx + 1, cy + 2)])):
            sc.fill(f & ~env, 'cloth_red', 2)
    gx0, gx1 = int(cx - L * 0.18), int(cx + L * 0.18); gy0 = int(y0 + H) + 2
    for x in (gx0 + 2, gx1 - 3): sc.vline(x, int(y0 + H) - 1, gy0, 'wood_dark', 2)
    sc.box(gx0, gy0, gx1, gy0 + 6, 'wood', 3); sc.hline(gx0, gx1, gy0, 'wood', 4); sc.box(gx0 + 1, gy0 + 5, gx1 - 1, gy0 + 6, 'wood', 2)
    for x in range(gx0 + 2, gx1 - 3, 5): sc.pane(x, gy0 + 1, x + 3, gy0 + 4)
    px = int(x0 + L) - 2                                                    # the propeller at the stern... seen on the bow here: a brass hub and a blur of blade
    return gy0

def blimp_ui():
    w, h = 72, 44; sc = SC(w, h, 801)
    gy0 = blimp_body(sc, 6, 4, 60, 26)
    sc.box(64, 15, 67, 19, 'brass', 4); sc.vline(68, 11, 24, 'steel', 4); sc.vline(69, 12, 23, 'steel', 3)
    img = AK.outline(sc.render(), PAL); return img

def blimp_dock(w, h):
    sc = SC(w, h, 802); gy = h - 3
    x0, x1 = 6, w - 6
    # the landing stage: boards on posts, a stair down at the front, a rail
    for x in (x0 + 2, x0 + 22, x0 + 42, x1 - 6): sc.box(x, gy - 12, x + 3, gy + 1, 'wood', 2)
    sc.box(x0, gy - 16, x1, gy - 11, 'wood', 3); sc.hline(x0, x1, gy - 16, 'wood', 4); sc.hline(x0, x1, gy - 12, 'wood', 2)
    for k in range(4): sc.box(x0 + 26 + k * 2, gy - 11 + k * 3, x0 + 40 - k * 2, gy - 9 + k * 3, 'wood_light', 3 - (k % 2))
    sc.hline(x0, x1, gy - 22, 'wood_dark', 3)
    for x in range(x0, x1 + 1, 8): sc.vline(x, gy - 22, gy - 16, 'wood_dark', 3)
    # the mooring mast: a lattice of iron, a beacon on top (a light: drawn bright)
    mx = x0 + 5                                                             # (1.17.0: at the left, so that the ship lies over the open road and not behind the house next door)
    sc.box(mx, 14, mx + 5, gy - 16, 'iron', 3); sc.vline(mx + 4, 14, gy - 16, 'iron', 2)
    for y in range(18, gy - 18, 6): sc.line(mx, y, mx + 4, y + 5, 'iron', 4)
    sc.box(mx - 2, 10, mx + 7, 14, 'iron', 3); sc.box(mx - 1, 5, mx + 6, 10, 'light_warm', 2); sc.box(mx, 6, mx + 3, 8, 'light_warm', 3)
    sc.box(mx - 2, 3, mx + 7, 5, 'iron', 3)
    sc.box(mx - 1, 16, mx + 6, 19, 'straw', 3)                           # the rope that holds the blimp's nose (1.17.0: the ship is a picture of its own: art270_blimps.py)
    img, lit, boxes = finish(sc, shadow=(w / 2.0, gy + 1.5, w / 2.0 - 4, 2.2))
    return img, lit, {'glass': boxes, 'lamp': [mx + 2 - w // 2, 7 - (h - 2)]}

def arena(w, h):
    """Champions' Isle's arena: two tiers of arches round its curve, a great gate with its portcullis, banners and flags."""
    sc = SC(w, h, 803); gy = h - 3; cx = w // 2
    x0, x1 = 4, w - 4; top = 26
    wall_stone(sc, x0, top, x1, gy + 1, 'sandstone', st=4, course=6, block=(12, 18), seed=803, eave=0, mortar=True)
    sc.shade(sc.rect(x0, top, x0 + 12, gy + 1), 1); sc.shade(sc.rect(x1 - 14, top, x1, gy + 1), -1); sc.shade(sc.rect(x1 - 6, top, x1, gy + 1), -1)
    for (yy, ah) in ((top + 8, 16), (top + 32, 18)):                      # the two tiers of arches
        sc.box(x0, yy - 3, x1, yy - 1, 'sandstone', 5)
        for x in range(x0 + 6, x1 - 8, 14):
            if abs(x + 4 - cx) < 16 and yy > top + 20: continue
            sc.box(x, yy, x + 9, yy + ah, 'ink', 2); sc.fill(sc.ell(x + 4.5, yy + 1, 4.5, 3) & (sc.yy < yy + 1), 'ink', 2)
            sc.box(x, yy + ah - 4, x + 9, yy + ah, 'sandstone', 2)
    sc.box(x0 - 1, top - 4, x1 + 1, top, 'sandstone', 5)
    for x in range(x0, x1, 6): sc.box(x, top - 8, x + 3, top - 4, 'sandstone', 4)
    gx0, gx1 = cx - 13, cx + 13                                            # the great gate
    sc.box(gx0 - 3, gy - 40, gx1 + 3, gy + 1, 'sandstone', 5); sc.box(gx0, gy - 34, gx1, gy + 1, 'ink', 2)
    sc.fill(sc.ell(cx, gy - 34, 13, 7) & (sc.yy < gy - 34), 'ink', 2)
    for x in range(gx0 + 2, gx1, 4): sc.vline(x, gy - 38, gy, 'iron', 3)
    for y in range(gy - 32, gy, 5): sc.hline(gx0, gx1, y, 'iron', 2)
    sc.box(cx - 5, gy - 47, cx + 5, gy - 41, 'gold', 3); sc.box(cx - 3, gy - 46, cx + 3, gy - 42, 'cloth_red', 3)
    for x in (gx0 - 14, gx1 + 7): banner(sc, x, top + 4, 26, 'cloth_blue')
    for x in (x0 + 10, cx - 3, x1 - 16): flag(sc, x, 4, 'cloth_red' if x != cx - 3 else 'cloth_yellow', 18)
    lantern(sc, gx0 - 5, gy - 26); lantern(sc, gx1 + 4, gy - 26)
    img, lit, boxes = finish(sc, shadow=(w / 2.0, gy + 1.5, w / 2.0 - 3, 2.2))
    return img, lit, {'glass': boxes}

# ------------------------------------------------------------------------------------------------ notice boards
def notice(flier):
    w, h = 26, 30; sc = SC(w, h, 810 + flier); gy = h - 3
    for x in (5, w - 7): sc.box(x, 8, x + 2, gy + 1, 'wood', 2); sc.vline(x, 8, gy + 1, 'wood', 3)
    sc.box(2, 1, w - 2, 4, 'wood_dark', 3); sc.hline(2, w - 2, 1, 'wood_dark', 4)
    sc.box(3, 4, w - 3, 18, 'wood', 2); sc.box(4, 5, w - 4, 17, 'cork' if False else 'clay', 4)
    for (x, y, c) in ((5, 6, 'ui_paper'), (12, 7, 'ui_paper'), (6, 12, 'ui_paper'), (14, 12, 'cloth_white')):
        sc.box(x, y, x + 6, y + 4, c, 3); sc.hline(x + 1, x + 5, y + 2, 'ink', 3); sc.px(x + 2, y, 'cloth_red', 3)
    if flier:                                                              # your flier on top: red and gold, a card drawn on it
        sc.box(8, 6, 18, 16, 'cloth_red', 3); sc.box(9, 7, 17, 15, 'cloth_red', 4); sc.box(11, 8, 15, 14, 'ui_paper', 4); sc.box(12, 9, 14, 13, 'gold', 4)
    img = AK.outline(sc.render(), PAL); img = contact_shadow(img, 13, gy + 1.5, 9, 1.8, PAL); return img

# ------------------------------------------------------------------------------------------------ the shop front's pieces
def sf_awning():
    w, h = 52, 14; sc = SC(w, h, 820)
    for x in range(1, w - 1):
        ramp = 'cloth_red' if ((x - 1) // 5) % 2 == 0 else 'cloth_white'
        sc.vline(x, 1, 10, ramp, 3); sc.vline(x, 7, 10, ramp, 2); sc.px(x, 1, ramp, 4)
        if (x - 1) % 5 in (1, 2, 3): sc.px(x, 10, ramp, 2)
        if (x - 1) % 5 == 2: sc.px(x, 11, ramp, 2)
    img = AK.outline(sc.render(), PAL); return img

def sf_banner():
    w, h = 14, 40; sc = SC(w, h, 821)
    sc.vline(2, 1, h - 2, 'wood_dark', 3); sc.px(2, 0, 'gold', 4); sc.hline(2, 12, 3, 'iron', 2)
    sc.box(4, 4, 12, 30, 'cloth_red', 3); sc.vline(11, 4, 30, 'cloth_red', 2); sc.vline(4, 4, 30, 'cloth_red', 4)
    sc.box(4, 30, 7, 33, 'cloth_red', 3); sc.box(9, 30, 12, 33, 'cloth_red', 2)
    sc.box(6, 9, 10, 15, 'gold', 4); sc.box(7, 10, 9, 14, 'ui_paper', 4); sc.hline(4, 12, 6, 'gold', 3); sc.hline(4, 12, 27, 'gold', 3)
    img = AK.outline(sc.render(), PAL); return img

def sf_board():
    w, h = 16, 22; sc = SC(w, h, 822); gy = h - 3
    sc.line(3, gy, 6, 2, 'wood', 2); sc.line(12, gy, 9, 2, 'wood', 2)
    face = sc.poly([(5, 2), (11, 2), (13, gy - 2), (3, gy - 2)]); sc.fill(face, 'wood', 3)
    sc.fill(face & sc.rect(5, 4, 12, gy - 4) & sc.poly([(6, 4), (10, 4), (11, gy - 4), (5, gy - 4)]), 'ink', 3)
    sc.box(7, 7, 10, 12, 'ui_paper', 4); sc.box(8, 8, 9, 11, 'gold', 4)
    sc.hline(6, 11, 14, 'ui_paper', 3)
    img = AK.outline(sc.render(), PAL); img = contact_shadow(img, 8, gy + 1.5, 6, 1.5, PAL); return img

def sf_led():
    """The lit sign over the door (two frames, the lights chasing round its edge): a card drawn in light. 30 x 26 (two frames of 13)."""
    w, h = 30, 26; out = Image.new('RGBA', (w, h))
    for f in range(2):
        sc = SC(w, 13, 823 + f)
        sc.box(1, 1, w - 1, 12, 'ink', 2); sc.box(2, 2, w - 2, 11, 'ink', 1)
        for x in range(2, w - 2, 2):
            on = ((x // 2) + f) % 2 == 0
            sc.px(x, 2, 'light_warm' if on else 'gold', 2 if on else 1); sc.px(x, 10, 'light_warm' if not on else 'gold', 2 if not on else 1)
        sc.box(11, 3, 19, 10, 'magic_blue', 3); sc.box(12, 4, 18, 9, 'magic_blue', 4); sc.box(14, 5, 16, 8, 'magic_gold', 4)
        for x in (5, 23): sc.box(x, 5, x + 3, 8, 'magic_red', 4 if f == 0 else 3)
        img = AK.outline(sc.render(), PAL); out.alpha_composite(img.crop((0, 0, w, 13)), (0, f * 13))
    return out

def sf_lights():
    """String lights for the length of the shop front (tiled across): two frames, bulbs lit in turn. 72 x 24 (two frames of 12)."""
    w, h = 72, 24; out = Image.new('RGBA', (w, h))
    for f in range(2):
        a = np.zeros((12, w, 4), np.uint8)
        for x in range(w):
            y = int(round(3 + 3.0 * math.sin(math.pi * (x % 24) / 24.0)))
            a[y, x, :3] = PAL.col('ink', 2); a[y, x, 3] = 255
        for k, x in enumerate(range(6, w, 12)):
            y = int(round(3 + 3.0 * math.sin(math.pi * (x % 24) / 24.0))) + 1
            on = (k + f) % 2 == 0
            col = PAL.col('light_warm', 2 if on else 0) if k % 3 != 1 else PAL.col('magic_pink', 4 if on else 2)
            for (dx, dy) in ((0, 0), (1, 0), (0, 1), (1, 1)): a[y + dy, x + dx, :3] = col; a[y + dy, x + dx, 3] = 255
            a[y + 2, x, :3] = PAL.col('ink', 2); a[y + 2, x, 3] = 255
        out.alpha_composite(Image.fromarray(a, 'RGBA'), (0, f * 12))
    return out

def shop_sign(tier):
    """The sign over your shop door, one for each sign you can buy: a painted board, a board hung from a bracket, a gilded sign, a gilded
    sign lit by two lanterns. A card is drawn on each (pictures, not words). 34 x 41, like the fixture it replaces."""
    w, h = 34, 41; sc = SC(w, h, 830 + tier); cx = w // 2
    if tier == 0:
        sc.box(3, 14, w - 3, 30, 'wood', 2); sc.box(4, 15, w - 4, 29, 'ui_paper', 3); sc.hline(4, w - 4, 15, 'ui_paper', 4)
        sc.box(cx - 4, 17, cx + 4, 28, 'cloth_red', 3); sc.box(cx - 3, 18, cx + 3, 27, 'ui_paper', 4); sc.box(cx - 2, 20, cx + 2, 25, 'cloth_red', 3)
    elif tier == 1:
        sc.box(2, 8, w - 2, 10, 'iron', 2); sc.vline(3, 6, 12, 'iron', 2); sc.vline(8, 10, 14, 'iron', 2); sc.vline(w - 9, 10, 14, 'iron', 2)
        sc.box(5, 14, w - 5, 32, 'wood_dark', 2); sc.box(6, 15, w - 6, 31, 'wood', 3); sc.hline(6, w - 6, 15, 'wood', 4)
        sc.box(cx - 5, 17, cx + 5, 30, 'ui_paper', 4); sc.box(cx - 4, 18, cx + 4, 29, 'cloth_blue', 3); sc.box(cx - 2, 21, cx + 2, 26, 'gold', 4)
    else:
        sc.box(2, 11, w - 2, 33, 'gold', 3); sc.hline(2, w - 2, 11, 'gold', 4); sc.vline(2, 11, 33, 'gold', 4); sc.vline(w - 3, 11, 33, 'gold', 2)
        sc.box(4, 13, w - 4, 31, 'cloth_navy', 2); sc.box(5, 14, w - 5, 30, 'cloth_navy', 3)
        for (x, c) in ((cx - 10, 'rarity_rare'), (cx - 3, 'rarity_mythic'), (cx + 4, 'rarity_epic')): emblem_card_s(sc, x, 17 + (2 if x != cx - 3 else 0), c)
        sc.box(cx - 3, 6, cx + 4, 11, 'gold', 4); sc.px(cx, 5, 'gold', 5); sc.box(2, 33, w - 2, 35, 'gold', 2)
        if tier == 3:
            for x in (0, w - 5):
                sc.box(x, 2, x + 5, 4, 'iron', 2); sc.box(x + 1, 4, x + 4, 9, 'light_warm', 2); sc.box(x + 2, 5, x + 3, 7, 'light_warm', 3); sc.hline(x, x + 5, 9, 'iron', 2)
    img = AK.outline(sc.render(), PAL)
    return img, Image.new('RGBA', (w, h)), {}

def emblem_card_s(sc, x, y, col):
    sc.box(x, y, x + 6, y + 9, 'ui_paper', 4); sc.box(x + 1, y + 1, x + 5, y + 8, col, 3); sc.px(x + 1, y + 1, col, 4)

ATLAS_CELLS = ['blimp_dock', 'arena'] + ['storefront_sign_%d' % k for k in range(4)]

def build(cell, w, h):
    if cell == 'blimp_dock': return blimp_dock(w, h)
    if cell == 'arena': return arena(w, h)
    return shop_sign(int(cell.split('_')[-1]))

def run():
    rows = []; items = []
    for k in range(5):
        day, lit, boxes = hall(k); save_file('assets/world/grand_hall_%d.png' % k, day, rows, items)
        if k < 3: lit = Image.new('RGBA', day.size, (0, 0, 0, 0))     # a lot and a building site stand dark at night: no one is in yet
        lit.save(P('assets/world/grand_hall_%d_lit.png' % k))
    save_file('assets/ui/blimp.png', blimp_ui(), rows, items)
    save_file('assets/world/notice_board.png', notice(0), rows, items); save_file('assets/world/notice_board_flier.png', notice(1), rows, items)
    save_file('assets/world/storefront_awning.png', sf_awning(), rows, items); save_file('assets/world/storefront_banner.png', sf_banner(), rows, items)
    save_file('assets/world/storefront_board.png', sf_board(), rows, items)
    save_file('assets/world/storefront_led.png', sf_led(), rows, items, parts=2); save_file('assets/world/storefront_lights.png', sf_lights(), rows, items, kind='fx')
    sheet(items, os.path.join(SHEETS, 'cityout_misc.png'), scale=4, cols=5, bg=PAL.col('grass_meadow', 4))
    rows += install(ATLAS_CELLS, build, sheet_name='cityout_misc_cells', new={'storefront_sign_%d' % k: (34, 41, 2, 1) for k in range(4)})
    return rows

if __name__ == '__main__':
    run()
