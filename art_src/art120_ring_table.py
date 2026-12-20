# 1.2.0: the card table. assets/ui/ring_table.png (640 x 340) lies under the whole game of the Ring (src/ring_window.gd _draw_arena), from
# under the rival's row of the screen (y 20) to the bottom. The field runs up and down: the rival plays along the top, you along the
# bottom, and three lanes run between you. A carved walnut table; a quilted green mat bound in gilt with a recessed, bracketed place for
# one card a side in each lane; a brass rail across the middle with a crossed-swords medallion and each lane's number; a framed seat for
# each player on the left; a tray for each deck on the right; and along the near edge a rail for your hand with a candle, coins and dice.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art92_cardsframe_kit import *     # noqa

W, H = 640, 340
TOP = 20
LANE_X = [208, 320, 432]; ROW_Y = [162, 28]; CW, CH = 62, 103; MID, MID_Y = 320, 146; SEAT_X = 74
BX0, BX1 = 150, 490
FELT = 'cloth_green'
def G(k): return C(FELT, k)
def WN(k): return C('ui_walnut', k)
def Y(y): return y - TOP

def table(a):
    rect(a, 0, 0, W, H, WN(2))                                         # the table: boards running across
    for y in range(6, H, 26): rect(a, 0, y, W, y + 1, WN(1))
    for (x, y, n) in ((30, 12, 40), (560, 40, 36), (20, 200, 30), (590, 150, 30), (40, 300, 50), (540, 330, 44)): rect(a, x, y, x + n, y + 1, WN(3))
    rect(a, 0, 0, W, 2, WN(4)); rect(a, 0, 2, W, 3, WN(0))
    for (x0, x1) in ((5, 146), (494, 635)):                              # a sunk panel either side of the mat: the players' seats, the decks
        rect(a, x0, Y(24), x1, Y(270), WN(0)); rect(a, x0 + 1, Y(25), x1 - 1, Y(269), WN(1)); rect(a, x0 + 1, Y(25), x1 - 1, Y(26), WN(0)); rect(a, x0 + 1, Y(268), x1 - 1, Y(269), WN(2))
        frame_rect(a, x0 + 3, Y(27), x1 - 3, Y(267), C('gold', 1))
        for (cx, cy) in ((x0 + 3, Y(27)), (x1 - 4, Y(27)), (x0 + 3, Y(266)), (x1 - 4, Y(266))): rect(a, cx - 1, cy - 1, cx + 2, cy + 2, C('gold', 3)); px(a, cx, cy, C('gold', 5))
    # the mat
    x0, y0, x1, y1 = BX0, Y(23), BX1, Y(271)
    rect(a, x0 - 1, y0 - 1, x1 + 1, y1 + 2, WN(0))
    rect(a, x0, y0, x1, y1, G(0)); rect(a, x0 + 3, y0 + 3, x1 - 3, y1 - 3, G(1))
    for yq in range(y0 + 8, y1 - 6, 12):                                 # quilted: a stitch at every crossing
        for xq in range(x0 + 8 + (6 if (yq // 12) % 2 else 0), x1 - 6, 12): px(a, xq, yq, G(0))
    frame_rect(a, x0 + 2, y0 + 2, x1 - 2, y1 - 2, C('gold', 2))
    for (cx, cy) in ((x0 + 2, y0 + 2), (x1 - 3, y0 + 2), (x0 + 2, y1 - 3), (x1 - 3, y1 - 3)):
        for k in range(-3, 4): rect(a, cx - (3 - abs(k)), cy + k, cx + (3 - abs(k)) + 1, cy + k + 1, C('gold', 3))
        px(a, cx, cy, C('gold', 5))

def lanes(a):
    yy, xx = np.mgrid[0:H, 0:W]
    for l, lx in enumerate(LANE_X):
        for side in (0, 1):                                              # a place for one card: sunk into the mat, a gilt bracket at each corner
            cl = 'cloth_blue' if side == 0 else 'cloth_red'
            sx0, sy0, sx1, sy1 = lx - 36, Y(ROW_Y[side]) - 4, lx + 36, Y(ROW_Y[side]) + CH + 4
            rect(a, sx0, sy0, sx1, sy1, G(2)); rect(a, sx0 + 1, sy0 + 1, sx1 - 1, sy1 - 1, G(0))
            rect(a, sx0 + 1, sy0 + 1, sx1 - 1, sy0 + 3, C('cloth_navy', 0)); rect(a, sx0 + 1, sy0 + 1, sx0 + 3, sy1 - 1, C('cloth_navy', 0))
            rect(a, sx0 + 4, sy0 + 4, sx1 - 4, sy1 - 4, C(cl, 0))
            frame_rect(a, sx0 + 4, sy0 + 4, sx1 - 4, sy1 - 4, C(cl, 2))
            for (cx, cy, dx, dy) in ((sx0, sy0, 1, 1), (sx1 - 1, sy0, -1, 1), (sx0, sy1 - 1, 1, -1), (sx1 - 1, sy1 - 1, -1, -1)):
                for k in range(9): px(a, cx + dx * k, cy, C('gold', 4 if k < 6 else 2)); px(a, cx, cy + dy * k, C('gold', 4 if k < 6 else 2))
                px(a, cx + dx, cy + dy, C('gold', 5))
            m = disc_mask(W, H, lx, (sy0 + sy1) // 2, 13); a[edge_of(m)] = C(cl, 1)                    # a faint seal where the card lies
            for k in range(-4, 5): px(a, lx + k, (sy0 + sy1) // 2 + (4 - abs(k)), C(cl, 1)); px(a, lx + k, (sy0 + sy1) // 2 - (4 - abs(k)), C(cl, 1))
    for (xd, ) in ((264, ), (376, )):                                    # between the lanes: a fine gilt line, a diamond at each half's middle
        for side in (0, 1):
            ya, yb = Y(ROW_Y[side]) + 2, Y(ROW_Y[side]) + CH - 2
            for y in range(ya, yb, 3): px(a, xd, y, C('gold', 1))
            cy = (ya + yb) // 2
            for k in range(-3, 4): rect(a, xd - (3 - abs(k)), cy + k, xd + (3 - abs(k)) + 1, cy + k + 1, C('gold', 2))
            px(a, xd, cy, C('gold', 4))
    # the rail across the middle: brass on dark wood, studded, each lane's number on it and a medallion with crossed swords
    ry0, ry1 = Y(MID_Y) - 6, Y(MID_Y) + 6
    rect(a, BX0 + 3, ry0 - 1, BX1 - 3, ry1 + 1, WN(0)); rect(a, BX0 + 3, ry0, BX1 - 3, ry1, WN(1)); rect(a, BX0 + 3, ry0, BX1 - 3, ry0 + 1, C('gold', 3)); rect(a, BX0 + 3, ry1 - 1, BX1 - 3, ry1, C('gold', 1))
    for x in range(BX0 + 10, BX1 - 8, 14): px(a, x, Y(MID_Y), C('gold', 3)); px(a, x, Y(MID_Y) - 1, C('gold', 5))
    for l, lx in enumerate(LANE_X):
        if l == 1: continue
        rect(a, lx - 9, ry0 + 2, lx + 10, ry1 - 2, WN(0)); frame_rect(a, lx - 9, ry0 + 2, lx + 10, ry1 - 2, C('gold', 2))
        for k in range(l + 1): rect(a, lx - 1 - l * 2 + k * 4, Y(MID_Y) - 1, lx + 1 - l * 2 + k * 4, Y(MID_Y) + 1, C('gold', 5))
    cy = Y(MID_Y); d = disc_mask(W, H, MID, cy, 13)
    a[d] = C('brass', 2); a[disc_mask(W, H, MID, cy, 11)] = WN(0); a[edge_of(d)] = C('brass', 0); a[edge_of(disc_mask(W, H, MID, cy, 11))] = C('gold', 4)
    for k in range(-6, 7):                                               # two swords, crossed
        px(a, MID + k, cy + k, C('ui_paper', 3)); px(a, MID + k, cy - k, C('ui_paper', 4))
    for (dx, dy) in ((-6, -6), (6, -6)): px(a, MID + dx, cy + dy, C('ui_paper', 4))
    for s in (-1, 1):
        rect(a, MID + s * 5 - 1, cy + 4, MID + s * 5 + 2, cy + 5, C('gold', 4)); px(a, MID + s * 7, cy + 7, C('gold', 3))

def seats(a):
    yy, xx = np.mgrid[0:H, 0:W]
    for side in (0, 1):
        cl = 'cloth_blue' if side == 0 else 'cloth_red'; sx = SEAT_X
        x0, y0 = sx - 30, Y(ROW_Y[side]) + 2; x1, y1 = sx + 30, y0 + 64
        rect(a, x0 - 1, y0 - 1, x1 + 1, y1 + 1, WN(0)); rect(a, x0, y0, x1, y1, C('gold', 3)); rect(a, x0, y0, x1, y0 + 1, C('gold', 5)); rect(a, x0, y1 - 1, x1, y1, C('gold', 1))
        rect(a, x0 + 2, y0 + 2, x1 - 2, y1 - 2, C(cl, 1)); rect(a, x0 + 2, y0 + 2, x1 - 2, y0 + 4, C(cl, 0))
        m = ell_mask(W, H, sx, y0 + 30, 22, 24) & (xx > x0 + 2) & (xx < x1 - 3) & (yy > y0 + 3) & (yy < y1 - 2); a[m] = C(cl, 2)
        rect(a, x0 + 2, y1 - 9, x1 - 2, y1 - 2, WN(2)); rect(a, x0 + 2, y1 - 9, x1 - 2, y1 - 8, WN(4)); rect(a, x0 + 2, y1 - 3, x1 - 2, y1 - 2, WN(1))
        for (qx, qy) in ((x0 + 3, y0 + 3), (x1 - 5, y0 + 3)): rect(a, qx, qy, qx + 2, qy + 2, C('gold', 4))
        # the tray its deck lies in, on the right
        dx0, dy0 = 596, Y(ROW_Y[side]) + (2 if side == 1 else 67); dx1, dy1 = dx0 + 34, dy0 + 34
        rect(a, dx0, dy0, dx1, dy1, WN(0)); rect(a, dx0 + 1, dy0 + 2, dx1 - 1, dy1 - 1, G(0)); frame_rect(a, dx0, dy0, dx1, dy1, C('gold', 2))
    cy = Y(MID_Y)                                                        # between the seats: a brass leaf
    for k in range(-5, 6): rect(a, SEAT_X - (5 - abs(k)) * 3, cy + k, SEAT_X + (5 - abs(k)) * 3 + 1, cy + k + 1, C('brass', 2))
    for k in range(-3, 4): rect(a, SEAT_X - (3 - abs(k)) * 2, cy + k, SEAT_X + (3 - abs(k)) * 2 + 1, cy + k + 1, C('gold', 4))
    px(a, SEAT_X, cy, C('gold', 5)); rect(a, 16, cy, 44, cy + 1, C('gold', 1)); rect(a, 105, cy, 133, cy + 1, C('gold', 1))

def rail(a):
    yy, xx = np.mgrid[0:H, 0:W]
    y0 = Y(274)                                                          # the near edge: a rail your hand lies on
    rect(a, 0, y0 - 1, W, y0, WN(0)); rect(a, 0, y0, W, H, WN(3)); rect(a, 0, y0, W, y0 + 1, WN(4)); rect(a, 0, y0 + 1, W, y0 + 2, C('gold', 2)); rect(a, 0, H - 3, W, H, WN(1))
    for y in range(y0 + 14, H - 4, 22): rect(a, 0, y, W, y + 1, WN(2))
    fx0, fx1 = 132, 508
    rect(a, fx0 - 1, y0 + 5, fx1 + 1, H, WN(0)); rect(a, fx0, y0 + 6, fx1, H, G(0)); rect(a, fx0 + 2, y0 + 8, fx1 - 2, H, G(1)); rect(a, fx0 + 2, y0 + 8, fx1 - 2, y0 + 9, C('cloth_navy', 0))
    frame_rect(a, fx0 + 4, y0 + 10, fx1 - 4, H + 4, C('gold', 2))
    # on the rail to the right: a candle in a brass dish, a stack of coins, two dice
    for bx, by in ((528, Y(322)), (620, Y(308))):
        sh = ell_mask(W, H, bx + 1, by + 9, 9, 2); a[sh] = WN(1)
        dish = ell_mask(W, H, bx + 0.5, by + 7, 8.5, 3); a[dish] = C('brass', 3); a[dish & (yy >= by + 8)] = C('brass', 2); a[edge_of(dish)] = C('brass', 0)
        rect(a, bx - 2, by - 6, bx + 3, by + 7, C('ui_paper', 3)); rect(a, bx - 2, by - 6, bx - 1, by + 7, C('ui_paper', 4)); rect(a, bx + 2, by - 6, bx + 3, by + 7, C('ui_paper', 1))
        rect(a, bx - 2, by - 7, bx + 3, by - 6, C('fire', 2)); px(a, bx, by - 8, WN(0)); px(a, bx + 3, by - 2, C('ui_paper', 4)); px(a, bx + 3, by - 1, C('ui_paper', 3))
    cx, cy = 566, Y(346)
    a[ell_mask(W, H, cx + 2, cy + 3, 11, 3)] = WN(1)
    for k in range(5):
        m = ell_mask(W, H, cx + (k % 2), cy - k * 3, 9, 3); a[m] = C('gold', 3); a[m & (yy >= cy - k * 3 + 1)] = C('gold', 2); a[edge_of(m)] = C('gold', 0)
    m = ell_mask(W, H, cx, cy - 12, 9, 3); a[inner_edge(m)] = C('gold', 5)
    m2 = ell_mask(W, H, cx + 17, cy + 2, 8, 3); a[m2] = C('gold', 3); a[edge_of(m2)] = C('gold', 0); px(a, cx + 15, cy + 1, C('gold', 5))
    for (dx, dy, pips) in ((596, Y(338), ((2, 2), (6, 6), (4, 4))), (607, Y(346), ((2, 2), (6, 2), (2, 6), (6, 6)))):
        rect(a, dx + 1, dy + 9, dx + 10, dy + 10, WN(1)); rect(a, dx, dy, dx + 9, dy + 9, C('ui_paper', 4)); rect(a, dx, dy + 7, dx + 9, dy + 9, C('ui_paper', 2)); frame_rect(a, dx, dy, dx + 9, dy + 9, WN(0))
        for (qx, qy) in pips: px(a, dx + qx, dy + qy, C('cloth_red', 1)); px(a, dx + qx - 1, dy + qy, C('cloth_red', 1))

def panels(a):
    # sockets beside each seat for what that player has in play, and a stand on the right where the rival's last card is shown
    for side in (0, 1):
        top = Y(ROW_Y[side]) + 2
        for i in range(10):
            x, y = 110 + (i % 2) * 18, top + (i // 2) * 18
            rect(a, x - 1, y - 1, x + 17, y + 17, WN(0)); rect(a, x, y, x + 16, y + 16, WN(1)); rect(a, x, y, x + 16, y + 1, WN(0)); rect(a, x, y, x + 1, y + 16, WN(0)); px(a, x + 15, y + 15, WN(2))
    x0, y0, x1, y1 = 503, Y(25), 567, Y(131)
    rect(a, x0, y0, x1, y1, WN(0)); rect(a, x0 + 1, y0 + 1, x1 - 1, y1 - 1, WN(1)); frame_rect(a, x0 + 3, y0 + 3, x1 - 3, y1 - 3, C('gold', 1))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    for k in range(-7, 8): rect(a, cx - (7 - abs(k)), cy + k, cx + (7 - abs(k)) + 1, cy + k + 1, WN(0))
    for k in range(-5, 6): px(a, cx - (5 - abs(k)), cy + k, C('gold', 2)); px(a, cx + (5 - abs(k)), cy + k, C('gold', 2))
    px(a, cx, cy, C('gold', 4))
    for (qx, qy, dx, dy) in ((x0 + 3, y0 + 3, 1, 1), (x1 - 4, y0 + 3, -1, 1), (x0 + 3, y1 - 4, 1, -1), (x1 - 4, y1 - 4, -1, -1)):
        for k in range(5): px(a, qx + dx * k, qy, C('gold', 3)); px(a, qx, qy + dy * k, C('gold', 3))

def build():
    a = new(W, H, (0, 0, 0, 255)); table(a); lanes(a); seats(a); panels(a); rail(a)
    a[..., 3] = 255
    img(a).save(P('assets/ui/ring_table.png'))
    return a

if __name__ == '__main__':
    a = build(); out = os.environ.get('CF_SHEETS', '/tmp/peek_cardsframe/sheets'); os.makedirs(out, exist_ok=True)
    img(a).resize((W * 2, H * 2), Image.NEAREST).save('/tmp/ring_table.png')
    r = report(img(a), PAL, 'tile', 'ring_table'); print(report_line(r))
