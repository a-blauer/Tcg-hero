# 0.92.0 (cardsframe): the card-game table's arena, assets/ui/ring_field.png (608 x 174): the table's rows 20-193 exactly as they are shown,
# one blit (src/ring_window.gd _draw_arena). Rows 0-26: the stands, packed with a crowd, over a stone wall with team banners (blue on your
# side, red on the rival's). Rows 27-173: the sand floor, calm (one base tone, a few large soft patches, placed pebbles and scuffs), the
# wall's shadow along its foot, the three chalked lanes a side and the centre line, a rug for each player (blue left, red right) and a
# brazier in each corner with its warm pool of light (the flames are drawn moving, by the game, over the bowls).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art92_cardsframe_kit import *     # noqa

W, H = 608, 174
TOP = 20                     # the table row this image starts at
LANE_Y = [54, 100, 146]; LANE_H = 40; LX0, LX1 = 96, 512; MID = 304
SAND = 'sand'

def stands(a):
    rng = np.random.default_rng(92)
    rect(a, 0, 0, W, 19, C('ui_walnut', 1))                         # the stands' shade
    rect(a, 0, 9, W, 10, C('ui_walnut', 2)); rect(a, 0, 17, W, 19, C('ui_walnut', 0))
    cloths = ['cloth_red', 'cloth_blue', 'cloth_green', 'cloth_yellow', 'cloth_purple', 'cloth_teal', 'cloth_orange', 'cloth_white', 'cloth_brown', 'cloth_pink']
    skins = ['skin_1', 'skin_2', 'skin_3', 'skin_4', 'skin_5', 'skin_6']
    for row, (y0, step, dark) in enumerate(((2, 7, 1), (9, 6, 0))):  # two tiers: the back row smaller and in shade
        x = 1 + row * 3
        while x < W - 5:
            cl = cloths[rng.integers(len(cloths))]; sk = skins[rng.integers(len(skins))]
            if x < MID and rng.random() < 0.35: cl = 'cloth_blue'
            if x >= MID and rng.random() < 0.35: cl = 'cloth_red'
            hy = y0 + int(rng.integers(0, 2))
            body = C(cl, 1 if dark else 2); body_l = C(cl, 2 if dark else 3)
            rect(a, x, hy + 3, x + 5, hy + 8, body); rect(a, x, hy + 3, x + 2, hy + 4, body_l)   # shoulders
            rect(a, x + 1, hy, x + 4, hy + 3, C(sk, 1 if dark else 2)); px(a, x + 1, hy, C(sk, 2 if dark else 3))  # a head, lit from the left
            if rng.random() < 0.3:                                    # hair or a hat
                hr = ['hair_brown', 'hair_black', 'hair_blond', 'hair_auburn', 'hair_gray'][rng.integers(5)]
                rect(a, x + 1, hy - 1, x + 4, hy, C(hr, 1 if dark else 2))
            if not dark and rng.random() < 0.08:                      # now and then an arm up with a team pennant
                tc = 'cloth_blue' if x < MID else 'cloth_red'
                rect(a, x + 4, hy - 3, x + 5, hy + 3, C(cl, 2)); rect(a, x + 5, hy - 5, x + 8, hy - 3, C(tc, 3)); px(a, x + 8, hy - 4, C(tc, 3)); px(a, x + 5, hy - 3, C(tc, 2))
            x += step + int(rng.integers(0, 2))
    # the wall: coping, blocks, a dark foot
    rect(a, 0, 19, W, 27, C('stone', 3)); rect(a, 0, 19, W, 20, C('stone', 5)); rect(a, 0, 20, W, 21, C('stone', 4)); rect(a, 0, 26, W, 27, C('stone', 1))
    for x in range(0, W, 16):
        rect(a, x, 21, x + 1, 26, C('stone', 2))
    for x in range(8, W, 16):
        rect(a, x, 23, x + 1, 26, C('stone', 2))
    rect(a, 0, 23, W, 24, C('stone', 2))
    for x in range(0, W, 16): px(a, x + 1, 21, C('stone', 4)); px(a, x + 9, 24, C('stone', 4))
    for bx, tc in ((40, 'cloth_blue'), (168, 'cloth_blue'), (424, 'cloth_red'), (552, 'cloth_red')):   # team banners on the wall
        rect(a, bx - 1, 19, bx + 13, 20, C('wood', 1))
        rect(a, bx, 20, bx + 12, 29, C(tc, 2)); rect(a, bx, 20, bx + 1, 29, C(tc, 3)); rect(a, bx + 11, 20, bx + 12, 29, C(tc, 1))
        for k in range(6): px(a, bx + k, 29 + (k if k < 3 else 5 - k) // 1 - 0, C(tc, 2)); px(a, bx + 11 - k, 29 + (k if k < 3 else 5 - k), C(tc, 2))
        rect(a, bx + 4, 23, bx + 8, 25, C('gold', 3)); px(a, bx + 5, 22, C('gold', 4)); px(a, bx + 6, 25, C('gold', 2))
        a[edge_of(np.all(a == np.array(C(tc, 2)), -1) | np.all(a == np.array(C(tc, 3)), -1) | np.all(a == np.array(C(tc, 1)), -1)) & (np.mgrid[0:H, 0:W][1] >= bx - 1) & (np.mgrid[0:H, 0:W][1] <= bx + 12) & (np.mgrid[0:H, 0:W][0] > 20)] = C(tc, 0)

def floor(a):
    y0 = 27
    rect(a, 0, y0, W, H, C(SAND, 4))
    yy, xx = np.mgrid[0:H, 0:W]
    # large, soft patches one step off the base (never noise): a few lighter worn places in the middle of the lanes, darker ones at the edges
    for (cx, cy, rx, ry, st) in ((200, 74, 70, 10, 5), (410, 120, 76, 10, 5), (300, 160, 120, 7, 5)):
        m = ell_mask(W, H, cx, cy, rx, ry) & (yy >= y0); a[m] = C(SAND, st)
    rect(a, 0, y0, W, y0 + 3, C(SAND, 2)); rect(a, 0, y0 + 3, W, y0 + 5, C(SAND, 3))    # the wall's shadow on the sand (light from the top left)
    for (x, y) in ((70, 40), (150, 128), (236, 52), (338, 98), (377, 150), (455, 44), (545, 98), (30, 98), (585, 132), (268, 170), (120, 172), (500, 170)):
        px(a, x, y, C('stone', 4)); px(a, x + 1, y, C('stone', 3)); px(a, x, y + 1, C('stone', 3)); px(a, x + 1, y + 1, C('stone', 2)); px(a, x + 2, y + 1, C(SAND, 2))   # a few stones, placed, each with its shade
    # the chalk: three lanes a side and the centre line (in table rows), a lit line and a duller shadow under it
    chalk, dull = C(SAND, 7), C(SAND, 5)
    for ly in LANE_Y:
        t, b = ly - TOP, ly - TOP + LANE_H - 1
        rect(a, LX0 + 1, t, LX1 - 1, t + 1, chalk); rect(a, LX0 + 1, b, LX1 - 1, b + 1, chalk)
        rect(a, LX0, t + 1, LX0 + 1, b, chalk); rect(a, LX1 - 1, t + 1, LX1, b, chalk)
        rect(a, LX0 + 1, t + 1, LX1 - 1, t + 2, dull); rect(a, LX0 + 1, t + 1, LX0 + 2, b, dull)
        for (x, y) in ((LX0 + 40, t), (LX0 + 141, b), (LX1 - 70, t), (LX1 - 160, b)): rect(a, x, y, x + 3, y + 1, C(SAND, 5))   # the chalk worn through in places
    rect(a, MID, 50 - TOP, MID + 1, 190 - TOP, chalk)
    for y in range(50 - TOP, 190 - TOP, 9): rect(a, MID, y + 6, MID + 1, y + 8, C(SAND, 5))
    # each player's rug: blue on your side, red on the rival's, a dark edge and a gold fringe at the ends
    for cx, tc in ((50, 'cloth_blue'), (558, 'cloth_red')):
        x0, x1, t, b = cx - 26, cx + 26, 116 - TOP, 142 - TOP
        rect(a, x0 - 1, t + 2, x1 + 2, b + 3, C(SAND, 2))                 # its shadow
        rect(a, x0, t, x1, b, C(tc, 2)); rect(a, x0, t, x1, t + 1, C(tc, 3)); rect(a, x0, b - 1, x1, b, C(tc, 1))
        rect(a, x0 + 3, t + 3, x1 - 3, b - 3, C(tc, 1)); rect(a, x0 + 4, t + 4, x1 - 4, b - 4, C(tc, 2))
        rect(a, x0 + 4, t + 4, x1 - 4, t + 5, C(tc, 3))
        for k in range(x0 + 6, x1 - 6, 4): px(a, k, t + 2, C('gold', 3)); px(a, k, b - 3, C('gold', 2))
        frame_rect(a, x0 - 1, t - 1, x1 + 1, b + 1, C(tc, 0))
        for y in range(t, b, 2): px(a, x0 - 2, y, C('gold', 2)); px(a, x1 + 1, y, C('gold', 2))
    # a brazier at each corner by the wall, and its warm pool of light on the sand
    for bx in (14, 594):
        by = 60 - TOP
        pool = ell_mask(W, H, bx, by + 6, 22, 10) & (yy >= y0 + 3); a[pool & np.all(a == np.array(C(SAND, 4)), -1)] = C(SAND, 5)
        pool2 = ell_mask(W, H, bx, by + 6, 12, 5) & (yy >= y0 + 3); a[pool2 & (a[..., 0] > 150)] = C(SAND, 6)
        sh = ell_mask(W, H, bx, by + 10, 7, 2); a[sh] = C(SAND, 2)       # its contact shadow
        for (x0, x1) in ((bx - 5, bx - 2), (bx + 5, bx + 2)):             # a tripod: two splayed legs and one behind
            line(a, x0, by + 10, x1, by + 1, C('iron', 1))
        rect(a, bx, by + 1, bx + 1, by + 9, C('iron', 0))
        bowl = ell_mask(W, H, bx + 0.5, by - 2, 7.5, 4.5) & (yy >= by - 3); a[bowl] = C('iron', 3)
        a[bowl & (yy >= by + 0)] = C('iron', 2); a[bowl & (xx <= bx - 4) & (yy < by + 1)] = C('iron', 4)
        a[edge_of(bowl)] = C('iron', 0)
        rect(a, bx - 6, by - 4, bx + 8, by - 3, C('fire', 1)); rect(a, bx - 4, by - 4, bx + 5, by - 3, C('fire', 2))   # the coals, under the flame the game draws
        px(a, bx - 7, by - 3, C('iron', 4)); px(a, bx + 8, by - 3, C('iron', 2))

def build():
    a = new(W, H, (0, 0, 0, 255)); stands(a); floor(a)
    a[..., 3] = 255
    img(a).save(P('assets/ui/ring_field.png'))
    return a

if __name__ == '__main__':
    a = build(); out = os.environ.get('CF_SHEETS', '/tmp/peek_cardsframe/sheets'); os.makedirs(out, exist_ok=True)
    old = '/tmp/cf_old_ring_field.png'
    items = ([('before', Image.open(old).convert('RGBA'))] if os.path.exists(old) else []) + [('after', img(a))]
    sheet(items, out + '/ring_field.png', scale=2, cols=1, bg=(42, 36, 48))
    r = report(img(a), PAL, 'tile', 'ring_field'); print(report_line(r))
