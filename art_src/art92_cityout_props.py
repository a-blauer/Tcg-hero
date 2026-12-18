# 0.92.0: what stands in Inkhaven's streets, drawn to the art guide with the city-out kit. The old cells keep their places and sizes
# (data/props.json): the street lamp, the bench, the crate, the barrel, the small fountain, the flowerbed and the well. New cells go in the
# city-out band of assets/world/props.png (y 3800 up to 4100, PLAN.md): Fountain Square's own fountain (five tiles across), planters with
# clipped bay trees, a laundry line, sacks, flower pots, a cat on a doorstep, a hand cart, a chalk board, a stack of crates; and in the
# city-out band of buildings.png the street barriers and the North Gate's gatehouse. Every prop stands on row h - 3 with a soft contact
# shadow; lamps are drawn lit (they are lights: the game puts a "lamp" light in them).
import os, random
from art92_cityout_kit import *

PROPS = 'data/props.json'
ATLAS = P('assets/world/props.png')
BAND = 3800

def done(sc, shadow, parts=1):
    img = AK.outline(sc.render(), PAL)
    if shadow: img = contact_shadow(img, *shadow, pal=PAL)
    return img

# ------------------------------------------------------------------------------------------------ old cells
def lamp(w=12, h=30):
    """A cast-iron street lamp: a fluted post on a stepped foot, a four-paned lantern with a pointed cap, its glass lit warm."""
    sc = SC(w, h, 901); gy = h - 3; cx = w // 2
    lamp_post(sc, cx, gy)
    return done(sc, (cx, gy + 1, 4, 1.4))

def lamp_post(sc, cx, gy):
    """The street lamp drawn with its foot on row gy (28 px tall): also stands either side of the big fountain."""
    t = gy - 27
    sc.box(cx - 3, gy - 2, cx + 3, gy + 1, 'iron', 2); sc.hline(cx - 3, cx + 3, gy - 2, 'iron', 3)
    sc.box(cx - 1, t + 9, cx + 1, gy - 2, 'iron', 2); sc.vline(cx - 1, t + 9, gy - 2, 'iron', 3)
    sc.box(cx - 2, gy - 6, cx + 2, gy - 4, 'iron', 2)
    sc.box(cx - 3, t + 8, cx + 3, t + 10, 'iron', 3)                           # the lantern
    sc.box(cx - 3, t + 3, cx + 3, t + 8, 'light_warm', 2); sc.box(cx - 2, t + 4, cx, t + 7, 'light_warm', 3); sc.vline(cx, t + 3, t + 8, 'iron', 2)
    sc.box(cx - 4, t + 2, cx + 4, t + 3, 'iron', 3); sc.box(cx - 2, t + 1, cx + 2, t + 2, 'iron', 3); sc.px(cx - 1, t, 'iron', 4); sc.px(cx, t, 'iron', 4)

def bench(w=26, h=16):
    """A park bench: a broad back rail, the seat lit along its top, cast-iron ends."""
    sc = SC(w, h, 902); gy = h - 3
    sc.box(2, 2, w - 2, 5, 'wood', 3); sc.hline(2, w - 2, 2, 'wood', 4)                 # the back: one broad rail, its top edge lit
    sc.box(1, 7, w - 1, 10, 'wood', 4); sc.box(1, 10, w - 1, 12, 'wood', 2)               # the seat, its top in the light, its front edge in shade
    for x in (3, w - 5):                                                                  # cast-iron ends
        sc.box(x, 2, x + 2, gy + 1, 'iron', 2); sc.box(x, 7, x + 2, 10, 'iron', 3)
    return done(sc, (w / 2.0, gy + 1.2, w / 2.0 - 1, 1.6))

def crate(w=16, h=16):
    """A plank crate: its lit top seen from above, the front with a cross brace, the edges in darker wood."""
    sc = SC(w, h, 903); gy = h - 3
    sc.box(1, 1, w - 1, 5, 'wood_light', 3); sc.hline(1, w - 1, 1, 'wood_light', 4); sc.vline(w // 2, 1, 5, 'wood_light', 2)
    sc.box(1, 5, w - 1, gy + 1, 'wood_light', 2)
    sc.box(1, 5, w - 1, 7, 'wood', 2); sc.box(1, gy - 1, w - 1, gy + 1, 'wood', 2); sc.box(1, 5, 3, gy + 1, 'wood', 2); sc.box(w - 3, 5, w - 1, gy + 1, 'wood', 2)
    sc.line(3, gy - 1, w - 4, 7, 'wood', 3)
    return done(sc, (w / 2.0, gy + 1.2, w / 2.0, 1.6))

def barrel(w=16, h=20):
    """An oak barrel standing: staves lit on the left, two iron hoops, its round lid seen from above."""
    sc = SC(w, h, 904); gy = h - 3; cx = w / 2.0
    body = sc.rect(2, 4, w - 2, gy + 1) | sc.ell(cx, 4, 6, 2.5); sc.fill(body, 'wood', 3)
    sc.fill(body & (sc.xx >= w - 6), 'wood', 2); sc.fill(body & (sc.xx < 5), 'wood', 4)
    for y in (7, gy - 3): sc.box(2, y, w - 2, y + 2, 'iron', 2); sc.hline(2, w - 2, y, 'iron', 3)
    lid = sc.ell(cx, 3.5, 5.5, 2.2); sc.fill(lid, 'wood', 4); sc.fill(lid & (sc.yy >= 4), 'wood', 3)
    return done(sc, (cx, gy + 1.2, 6, 1.6))

def fountain(w=44, h=40, big=False):
    """A fountain: a round stone basin seen from above and in front, water in it catching the light, a pedestal with a bowl and the jet
    falling back in. big: Fountain Square's own, wider, with a second, higher bowl and a street lamp either side of it."""
    sc = SC(w, h, 905 + big); gy = h - 3; cx = w / 2.0
    rx = (w / 2.0 - 11) if big else (w / 2.0 - 2); ry = (12 if big else 7)
    by = gy - ry - 4                                                            # the basin's middle
    sc.fill(sc.ell(cx, by, rx, ry) | sc.rect(int(cx - rx), int(by), int(cx + rx) + 1, gy - 1), 'stone', 3)      # the basin wall
    sc.fill(sc.rect(int(cx - rx), int(by), int(cx + rx) + 1, gy - 1) & (sc.yy >= by + ry - 2), 'stone', 2)
    sc.fill(sc.ell(cx, by + ry - 1, rx, 3) & (sc.yy >= by + ry - 1), 'stone', 2)
    sc.fill(sc.ell(cx, by, rx, ry), 'stone', 4)                                # its rim, lit
    water = sc.ell(cx, by, rx - 2, ry - 2); sc.fill(water, 'water', 4)
    sc.fill(water & (sc.yy >= by + 1), 'water', 3)
    for (dx, dy, ww) in ((-rx * 0.5, -1, 4), (rx * 0.25, 1, 3), (-rx * 0.15, 2, 3)): sc.box(int(cx + dx), int(by + dy), int(cx + dx) + ww, int(by + dy) + 1, 'water', 6)
    ph = 14 if big else 11                                                     # the pedestal and its bowl
    sc.box(int(cx) - 2, int(by) - ph, int(cx) + 2, int(by) + 1, 'stone', 3); sc.vline(int(cx) - 2, int(by) - ph, int(by) + 1, 'stone', 4)
    bowl_y = int(by) - ph
    sc.fill(sc.ell(cx, bowl_y, 6 if not big else 8, 2.5), 'stone', 4); sc.fill(sc.ell(cx, bowl_y + 1, 6 if not big else 8, 2.0) & (sc.yy > bowl_y), 'stone', 3)
    sc.fill(sc.ell(cx, bowl_y - 0.5, 4 if not big else 6, 1.3), 'water', 5)
    top = bowl_y
    if big:
        sc.box(int(cx) - 1, bowl_y - 9, int(cx) + 1, bowl_y, 'stone', 3)
        top = bowl_y - 9; sc.fill(sc.ell(cx, top, 4, 1.6), 'stone', 4); sc.fill(sc.ell(cx, top - 0.5, 2.5, 1.0), 'water', 5)
    sc.box(int(cx) - 1, top - 6, int(cx) + 1, top - 1, 'water', 6); sc.px(int(cx) - 1, top - 7, 'foam', 1); sc.px(int(cx), top - 7, 'foam', 1)
    for s in (-1, 1):                                                           # the water falling back from the bowl
        for k in range(3): sc.px(int(cx + s * (6 + (2 if big else 0))) + (0 if s < 0 else -1), bowl_y + 2 + k * 2, 'water', 6)
    if big:
        for x in LAMPS_X: lamp_post(sc, int(cx) + x, gy)
    return done(sc, (cx, gy + 1.2, (w / 2.0 - 2) if big else rx, 2.0))

LAMPS_X = (-43, 43)                                                            # the big fountain's lamps, from its middle (props.json "lamps")

def flowerbed(w=30, h=16):
    """A raised bed: a low stone kerb, dark soil, flowers in clusters of three colours over leaves."""
    sc = SC(w, h, 907); gy = h - 3
    sc.box(1, 7, w - 1, gy + 1, 'stone', 3); sc.hline(1, w - 1, 7, 'stone', 4); sc.box(1, gy - 1, w - 1, gy + 1, 'stone', 2)
    sc.box(2, 5, w - 2, 9, 'soil', 3)
    for i, x in enumerate(range(3, w - 4, 4)):
        sc.box(x, 3, x + 3, 7, 'leaf', 3); sc.hline(x, x + 3, 3, 'leaf', 4)
        c = ('petal_red', 'petal_yellow', 'petal_white', 'petal_violet')[i % 4]
        sc.box(x, 1, x + 2, 3, c, 3); sc.hline(x, x + 2, 1, c, 4)
    return done(sc, (w / 2.0, gy + 1.2, w / 2.0 - 1, 1.5))

def well(w=26, h=32):
    """A stone well: a round wall of blocks with its dark water seen over the rim, a shingled roof on two posts, the windlass roller
    across under the roof and the bucket standing on the rim."""
    sc = SC(w, h, 908); gy = h - 3; cx = w / 2.0
    wall = sc.rect(3, gy - 11, w - 3, gy + 1); wall_stone(sc, 3, gy - 11, w - 3, gy + 1, 'stone', st=3, course=4, block=(5, 7), seed=908, eave=0, mortar=True)
    sc.shade(wall & (sc.xx >= w - 7), -1)
    sc.fill(sc.ell(cx, gy - 12, w / 2.0 - 3, 3), 'stone', 4); sc.fill(sc.ell(cx, gy - 12, w / 2.0 - 6, 1.5), 'water', 1)
    for x in (4, w - 6): sc.box(x, 9, x + 2, gy - 12, 'wood', 2); sc.vline(x, 9, gy - 12, 'wood', 3)
    roof = sc.poly([(1, 10), (cx, 1), (w - 1, 10)]); cover(sc, roof, 'wood_dark', 3, 'shingle', seed=9, marks=False); sc.shade(roof & (sc.xx >= cx), -1)
    sc.hline(1, w - 1, 10, 'wood_dark', 1)
    sc.box(6, 12, w - 6, 14, 'wood_light', 3); sc.hline(6, w - 6, 12, 'wood_light', 4)                 # the windlass roller
    sc.vline(w - 6, 12, 17, 'iron', 3); sc.hline(w - 6, w - 3, 17, 'iron', 3)                             # its crank
    sc.vline(int(cx), 14, gy - 15, 'straw', 2)                                                           # the rope down to the bucket on the rim
    sc.box(int(cx) - 3, gy - 16, int(cx) + 3, gy - 12, 'wood', 3); sc.hline(int(cx) - 3, int(cx) + 3, gy - 14, 'iron', 2)
    return done(sc, (cx, gy + 1.2, w / 2.0 - 2, 1.8))

# ------------------------------------------------------------------------------------------------ new cells: the square and the streets' life
def planter(w=22, h=30):
    """A square stone planter with a clipped bay tree: a round head of leaves on a straight stem."""
    sc = SC(w, h, 910); gy = h - 3; cx = w / 2.0
    sc.box(3, gy - 8, w - 3, gy + 1, 'stone_warm', 3); sc.hline(3, w - 3, gy - 8, 'stone_warm', 4); sc.box(2, gy - 9, w - 2, gy - 7, 'stone_warm', 4)
    sc.box(w - 6, gy - 7, w - 3, gy + 1, 'stone_warm', 2)
    sc.box(int(cx) - 1, 12, int(cx) + 1, gy - 8, 'bark', 3)
    head = sc.ell(cx, 9, 7.5, 7); sc.fill(head, 'leaf', 3); sc.fill(head & sc.ell(cx - 2, 7, 4.5, 4), 'leaf', 4); sc.fill(head & (sc.yy >= 12) | head & (sc.xx >= cx + 4), 'leaf', 2)
    sc.box(int(cx) - 3, 4, int(cx) - 1, 6, 'leaf', 5)
    return done(sc, (cx, gy + 1.2, w / 2.0 - 2, 1.6))

def laundry(w=48, h=30):
    """A washing line between two posts: a white sheet, a red shirt, a blue shirt and a striped towel, pegged on."""
    sc = SC(w, h, 911); gy = h - 3
    for x in (2, w - 4): sc.box(x, 4, x + 2, gy + 1, 'wood', 2); sc.vline(x, 4, gy + 1, 'wood', 3); sc.box(x - 1, 4, x + 3, 6, 'wood', 3)
    pts = [(x, 6 + int(round(2.5 * math.sin(math.pi * (x - 3) / (w - 6))))) for x in range(3, w - 3)]
    for (x, y) in pts: sc.px(x, y, 'cloth_gray', 2)
    def hang(x0, ww, hh, ramp, st, stripe=None):
        y0 = dict(pts).get(x0, 7) + 1
        sc.box(x0, y0, x0 + ww, y0 + hh, ramp, st); sc.vline(x0 + ww - 1, y0, y0 + hh, ramp, st - 1)
        if stripe: sc.hline(x0, x0 + ww, y0 + hh // 2, stripe, 3)
        sc.px(x0 + 1, y0 - 1, 'wood_light', 3); sc.px(x0 + ww - 2, y0 - 1, 'wood_light', 3)
    hang(5, 10, 12, 'cloth_white', 4); hang(17, 7, 8, 'cloth_red', 3); hang(26, 7, 8, 'cloth_blue', 3); hang(35, 6, 10, 'cloth_yellow', 3, stripe='cloth_white')
    return done(sc, (w / 2.0, gy + 1.2, w / 2.0 - 2, 1.4), parts=1)

def sacks(w=18, h=14):
    sc = SC(w, h, 912); gy = h - 3
    for (x, y, ww) in ((1, 4, 8), (8, 3, 9), (4, 0, 8)):
        s = sc.rrect(x, y, x + ww, gy + 1 if y > 1 else y + 7, 2); sc.fill(s, 'cloth_brown', 4); sc.fill(s & (sc.xx >= x + ww - 3), 'cloth_brown', 3)
        sc.hline(x + 2, x + ww - 2, y + 1, 'cloth_brown', 3)
    return done(sc, (w / 2.0, gy + 1.2, w / 2.0 - 1, 1.4))

def pots(w=18, h=18):
    """Two clay flower pots by a door: geraniums in one, a fern in the other."""
    sc = SC(w, h, 913); gy = h - 3
    for (x, top, flower) in ((1, 8, 'petal_red'), (9, 6, None)):
        sc.box(x + 1, top + 3, x + 7, gy + 1, 'clay', 4); sc.box(x, top + 2, x + 8, top + 4, 'clay', 5); sc.box(x + 5, top + 4, x + 7, gy + 1, 'clay', 3)
        sc.box(x + 1, top - 2, x + 7, top + 2, 'leaf', 3); sc.box(x + 2, top - 3, x + 6, top - 2, 'leaf', 4)
        if flower: sc.box(x + 1, top - 2, x + 3, top, flower, 3); sc.box(x + 5, top - 3, x + 7, top - 1, flower, 4)
        else: sc.px(x, top - 1, 'leaf', 3); sc.px(x + 7, top - 2, 'leaf', 4)
    return done(sc, (w / 2.0, gy + 1.2, w / 2.0 - 1, 1.4))

def cat(w=14, h=14):
    """A ginger cat sitting on a doorstep, side on, its tail round its feet: ears, a pale chest, one green eye."""
    sc = SC(w, h, 914); gy = h - 3
    body = sc.ell(6.5, gy - 3, 4.5, 4); sc.fill(body, 'fur_fox', 3); sc.fill(body & (sc.xx >= 8), 'fur_fox', 2)
    head = sc.ell(4.5, gy - 8, 3, 2.6); sc.fill(head, 'fur_fox', 4)
    sc.px(2, gy - 11, 'fur_fox', 3); sc.px(2, gy - 10, 'fur_fox', 3); sc.px(6, gy - 11, 'fur_fox', 3); sc.px(6, gy - 10, 'fur_fox', 3)
    sc.box(3, gy - 6, 5, gy - 2, 'fur_cream', 3)
    sc.px(3, gy - 9, 'leaf', 5)
    for x in range(7, 12): sc.px(x, gy, 'fur_fox', 3)
    sc.px(11, gy - 1, 'fur_fox', 3)
    sc.box(2, gy - 1, 4, gy + 1, 'fur_cream', 2)
    return done(sc, (6.5, gy + 1.2, 5, 1.2))

def cart(w=34, h=24):
    """A hand cart loaded with apples and a sack: two spoked wheels, shafts on the ground."""
    sc = SC(w, h, 915); gy = h - 3
    sc.box(4, 7, w - 6, 15, 'wood', 3); sc.hline(4, w - 6, 7, 'wood', 4); sc.box(4, 13, w - 6, 15, 'wood', 2)
    for x in range(7, w - 7, 6): sc.vline(x, 8, 13, 'wood', 2)
    sc.line(w - 6, 14, w - 1, gy, 'wood_dark', 2); sc.line(w - 6, 13, w - 1, gy - 1, 'wood', 3)
    for k in range(5): sc.box(6 + k * 3, 4 + (k % 2), 8 + k * 3, 6 + (k % 2), 'berry', 3 + (k % 2))
    sc.box(19, 2, 26, 7, 'cloth_brown', 4); sc.box(23, 2, 26, 7, 'cloth_brown', 3)
    whl = sc.ell(12, gy - 3, 4.5, 4.5); sc.fill(whl, 'wood_dark', 2); sc.fill(sc.ell(12, gy - 3, 3, 3), 'wood', 3); sc.fill(sc.ell(12, gy - 3, 1, 1), 'iron', 3)
    sc.line(9, gy - 3, 15, gy - 3, 'wood_dark', 2); sc.line(12, gy - 6, 12, gy, 'wood_dark', 2)
    return done(sc, (w / 2.0, gy + 1.2, w / 2.0 - 2, 1.6))

def chalkboard(w=14, h=20):
    """An A-frame board on the street with a picture chalked on it: two cards, one over the other, and a stroke under them."""
    sc = SC(w, h, 916); gy = h - 3
    face = sc.poly([(3, 1), (w - 3, 1), (w - 1, gy), (1, gy)]); sc.fill(face, 'wood', 3)
    sc.fill(face & sc.poly([(4, 3), (w - 4, 3), (w - 3, gy - 2), (3, gy - 2)]), 'ink', 3)
    sc.box(4, 5, 8, 11, 'cloth_white', 4); sc.box(7, 7, 11, 13, 'cloth_teal', 4); sc.vline(7, 7, 11, 'cloth_white', 3)      # two cards chalked, one over the other
    sc.hline(4, 9, 14, 'cloth_white', 3)
    return done(sc, (w / 2.0, gy + 1.2, w / 2.0 - 1, 1.4))

def crates2(w=20, h=24):
    """Two crates stacked, the top one a little askew, a sack against them."""
    sc = SC(w, h, 917); gy = h - 3
    def one(x0, y0, s):
        sc.box(x0, y0, x0 + s, y0 + 3, 'wood_light', 3); sc.hline(x0, x0 + s, y0, 'wood_light', 4)
        sc.box(x0, y0 + 3, x0 + s, y0 + s, 'wood_light', 2); sc.box(x0, y0 + 3, x0 + 2, y0 + s, 'wood', 2); sc.box(x0 + s - 2, y0 + 3, x0 + s, y0 + s, 'wood', 2)
        sc.box(x0, y0 + s - 2, x0 + s, y0 + s, 'wood', 2); sc.line(x0 + 2, y0 + s - 2, x0 + s - 3, y0 + 4, 'wood', 3); sc.line(x0 + 3, y0 + s - 2, x0 + s - 2, y0 + 4, 'wood', 3)
    one(1, gy - 12, 13); one(3, gy - 22, 10)
    s = sc.rrect(13, gy - 9, w - 1, gy + 1, 2); sc.fill(s, 'cloth_brown', 4); sc.fill(s & (sc.xx >= w - 3), 'cloth_brown', 3)
    return done(sc, (w / 2.0, gy + 1.2, w / 2.0 - 1, 1.5))

NEW_PROPS = {'fountain_square': (96, 64, lambda: fountain(96, 64, big=True), 0), 'planter': (22, 30, planter, 1), 'laundry': (48, 30, laundry, 1),
             'sacks': (18, 14, sacks, 1), 'pots': (18, 18, pots, 1), 'cat': (14, 14, cat, 0), 'cart': (34, 24, cart, 1), 'chalkboard': (14, 20, chalkboard, 1),
             'crates2': (20, 24, crates2, 1)}
OLD_PROPS = {'lamp': lamp, 'bench': bench, 'crate': crate, 'barrel': barrel, 'fountain': fountain, 'flowerbed': flowerbed, 'well': well}

# ------------------------------------------------------------------------------------------------ buildings-band cells: barriers and the North Gate
def barrier(w, h, along):
    """A street barrier: a striped rail on two trestles (along a row of tiles across a street running up the screen), or a blockade of a
    barrel and a crate (a column of tiles across a street running across the screen)."""
    sc = SC(w, h, 920 + along); gy = h - 3
    if along:
        for x in (2, w - 4): sc.line(x - 1, gy, x + 1, 6, 'wood', 2); sc.line(x + 3, gy, x + 1, 6, 'wood', 3)
        for x in range(0, w):
            ramp = 'cloth_red' if (x // 4) % 2 == 0 else 'cloth_white'
            sc.box(x, 5, x + 1, 9, ramp, 3); sc.px(x, 5, ramp, 4)
    else:
        b = sc.rect(1, 6, 9, gy + 1) | sc.ell(5, 6, 4, 1.8); sc.fill(b, 'wood', 3); sc.fill(b & (sc.xx >= 7), 'wood', 2)
        for y in (8, gy - 2): sc.hline(1, 9, y, 'iron', 2)
        sc.fill(sc.ell(5, 5.5, 3.5, 1.5), 'wood', 4)
        sc.box(8, gy - 8, w - 1, gy + 1, 'wood_light', 2); sc.box(8, gy - 10, w - 1, gy - 8, 'wood_light', 3); sc.line(9, gy - 1, w - 2, gy - 7, 'wood', 3)
    img = AK.outline(sc.render(), PAL); img = contact_shadow(img, w / 2.0, gy + 1.2, w / 2.0 - 1, 1.4, PAL)
    return img, Image.new('RGBA', (w, h)), {}

def north_gate(w=112, h=96):
    """The North Gate: two round towers of grey stone either side of the street, an arch between them with the portcullis drawn up, the
    city's banners, a lantern at each side of the way through. It stands over the gap in the city wall; you walk under the arch."""
    sc = SC(w, h, 930); gy = h - 3; cx = w // 2
    tw = 30
    for (a, sgn) in ((2, -1), (w - 2 - tw, 1)):
        b = a + tw
        wall_stone(sc, a, 24, b, gy + 1, 'stone', st=3, course=6, block=(7, 11), seed=930 + a, eave=0, mortar=True)
        sc.shade(sc.rect(a, 24, a + 4, gy + 1), 1); sc.shade(sc.rect(b - 7, 24, b, gy + 1), -1); sc.shade(sc.rect(b - 3, 24, b, gy + 1), -1)
        sc.box(a - 2, 18, b + 2, 25, 'stone', 4); sc.hline(a - 2, b + 2, 25, 'stone', 2)
        for x in range(a - 2, b + 2, 6): sc.box(x, 12, x + 4, 18, 'stone', 4); sc.vline(x + 3, 12, 18, 'stone', 3)
        sc.box(a + tw // 2 - 2, 34, a + tw // 2 + 2, 46, 'ink', 2)               # arrow slits
        sc.box(a + tw // 2 - 2, gy - 22, a + tw // 2 + 2, gy - 12, 'ink', 2)
        plinth(sc, a, b, gy, 4, 'stone', 2)
    ax0, ax1 = 2 + tw, w - 2 - tw                                              # the arch over the way
    wall_stone(sc, ax0, 30, ax1, gy - 26, 'stone', st=3, course=6, block=(8, 12), seed=939, eave=0, mortar=True)
    sc.box(ax0, 26, ax1, 31, 'stone', 4); sc.hline(ax0, ax1, 31, 'stone', 2)
    for x in range(ax0, ax1, 6): sc.box(x, 21, x + 4, 26, 'stone', 4)
    sc.fill(sc.ell(cx, gy - 26, (ax1 - ax0) / 2.0, 9) & (sc.yy >= gy - 32) & (sc.xx >= ax0) & (sc.xx < ax1), 'stone', 3)
    hole = sc.rect(ax0, gy - 26, ax1, gy + 1) | (sc.ell(cx, gy - 26, (ax1 - ax0) / 2.0 - 2, 7) & (sc.xx >= ax0) & (sc.xx < ax1))
    sc.clear(hole)
    for x in range(ax0 + 3, ax1 - 2, 4): sc.box(x, gy - 33, x + 1, gy - 27, 'iron', 2)      # the portcullis, drawn up into the arch
    sc.box(ax0, gy - 28, ax1, gy - 26, 'iron', 2)
    shield = sc.poly([(cx - 4.5, 32.5), (cx + 4.5, 32.5), (cx + 4.5, 38.5), (cx, 42.5), (cx - 4.5, 38.5)]); sc.fill(shield, 'gold', 3)      # the city's arms: a shield, red over green
    field = sc.poly([(cx - 3.5, 33.5), (cx + 3.5, 33.5), (cx + 3.5, 38.2), (cx, 41.3), (cx - 3.5, 38.2)]); sc.fill(field, 'cloth_green', 3)
    sc.fill(field & (sc.yy < 37), 'cloth_red', 3); sc.fill(field & (sc.yy == 37), 'gold', 4)
    for x in (ax0 - 9, ax1 + 3):
        sc.hline(x - 1, x + 7, 47, 'iron', 2); sc.box(x, 48, x + 6, 72, 'cloth_green', 3); sc.vline(x + 5, 48, 72, 'cloth_green', 2); sc.vline(x, 48, 72, 'cloth_green', 4)
        sc.box(x + 1, 53, x + 5, 58, 'gold', 4)
    lantern(sc, ax0 - 4, gy - 22); lantern(sc, ax1 + 3, gy - 22)
    img, lit, boxes = finish(sc, shadow=None)
    img = contact_shadow(img, 2 + tw / 2.0, gy + 1.2, tw / 2.0 + 1, 1.8, PAL); img = contact_shadow(img, w - 2 - tw / 2.0, gy + 1.2, tw / 2.0 + 1, 1.8, PAL)
    return img, lit, {'lamp': [[ax0 - 3 - w // 2, gy - 20 - (h - 2)], [ax1 + 4 - w // 2, gy - 20 - (h - 2)]]}

def build_cell(cell, w, h):
    if cell == 'street_barrier_h': return barrier(w, h, True)
    if cell == 'street_barrier_v': return barrier(w, h, False)
    return north_gate(w, h)

# ------------------------------------------------------------------------------------------------ install
def install():
    from art92_cityout_atlas import install as install_cells, SHEETS
    data = load_json(PROPS); atlas = Image.open(ATLAS).convert('RGBA'); rows = []; items = []
    # place the new cells in the band, left to right in rows, in the same order every run: a re-run takes its own cells out of the
    # band first and packs them afresh, so the result is the same on a fresh copy of base93 and on a tree it has already run on
    for k in NEW_PROPS:
        if k in data and int(data[k]['y']) >= BAND:
            m = data.pop(k); atlas.paste(Image.new('RGBA', (int(m['w']), int(m['h']))), (int(m['x']), int(m['y'])))
    x, y, row_h = 0, BAND, 0
    for k, (w, h, fn, solid) in NEW_PROPS.items():
        if x + w > 512: x = 0; y += row_h + 2; row_h = 0
        taken = [v for kk, v in data.items() if int(v['y']) >= BAND and kk != k]
        while any(x < int(v['x']) + int(v['w']) and int(v['x']) < x + w and y < int(v['y']) + int(v['h']) and int(v['y']) < y + h for v in taken):
            x += 2
            if x + w > 512: x = 0; y += 2
        data[k] = {'x': x, 'y': y, 'w': w, 'h': h, 'solid': solid, 'harvest': None, 'hp': 0, 'sway': False, 'glow': False, 'foot': None}
        x += w + 2; row_h = max(row_h, h)
    data['fountain_square']['lamps'] = [[x, -24] for x in LAMPS_X]           # where its lamps' lights hang, from its foot (Town lights them)
    need = max(int(v['y']) + int(v['h']) for v in data.values())
    if atlas.height < need:
        big = Image.new('RGBA', (atlas.width, need)); big.paste(atlas, (0, 0)); atlas = big
    elif atlas.height > need and atlas.crop((0, need, atlas.width, atlas.height)).getbbox() is None:
        atlas = atlas.crop((0, 0, atlas.width, need))                     # nothing below the last cell: the sheet ends there
    for k, fn in list(OLD_PROPS.items()) + [(k, v[2]) for k, v in NEW_PROPS.items()]:
        m = data[k]; im = fn() if k not in OLD_PROPS else fn(int(m['w']), int(m['h']))
        assert im.size == (int(m['w']), int(m['h'])), (k, im.size, m)
        atlas.paste(Image.new('RGBA', im.size), (int(m['x']), int(m['y']))); atlas.alpha_composite(im, (int(m['x']), int(m['y'])))
        r = report(im, PAL, 'small' if im.width * im.height <= 400 else 'sprite', k); rows.append(r); print(report_line(r)); items.append((k, im))
    atlas.save(ATLAS); save_json(PROPS, data)
    sheet(items, os.path.join(SHEETS, 'cityout_props.png'), scale=4, cols=6, bg=PAL.col('stone_warm', 3))
    rows += install_cells(['street_barrier_h', 'street_barrier_v', 'north_gate'], build_cell, sheet_name='cityout_gate',
                          new={'street_barrier_h': (16, 20, 1, 1), 'street_barrier_v': (16, 20, 1, 1), 'north_gate': (112, 96, 7, 2)})
    return rows

if __name__ == '__main__':
    install()
