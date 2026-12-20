# 1.2.0: the card table. assets/ui/ring_table.png (640 x 224) takes the place of the arena under the game of the Ring (src/ring_window.gd
# _draw_arena): the table's rows 22-245 exactly as shown, one blit. A walnut table with a green felt playmat on it, bound in gilt: a
# seam and a medallion down the middle, three lanes ruled across, and in each lane a place for one card a side, cut into the felt and
# edged in the player's color (blue on your side, red on the rival's). A framed seat for each player at either end, a place for the
# rival's deck in the far corner, and a candle in a brass dish in each near corner (the game draws their flames).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art92_cardsframe_kit import *     # noqa

W, H = 640, 224
TOP = 22
LANE_Y = [44, 108, 172]; LANE_H = 54; LX0, LX1 = 108, 532; MID = 320
SLOT_X = [212, 428]; SEAT_X = [54, 586]; FEET = 138
FELT = 'cloth_green'
def G(k): return C(FELT, k)

def table(a):
    rect(a, 0, 0, W, H, C('ui_walnut', 2))                            # the table itself: boards running across, lit along the far edge
    for y in range(0, H, 32): rect(a, 0, y, W, y + 1, C('ui_walnut', 1))
    rect(a, 0, 0, W, 2, C('ui_walnut', 4)); rect(a, 0, 2, W, 3, C('ui_walnut', 3)); rect(a, 0, H - 2, W, H, C('ui_walnut', 0))
    # the mat: one quiet green, a shade deeper round its edge, bound in a single gilt line
    x0, y0, x1, y1 = 5, 5, W - 5, H - 5
    rect(a, x0 + 1, y1, x1 + 1, y1 + 2, C('ui_walnut', 0))
    rect(a, x0, y0, x1, y1, G(0)); rect(a, x0 + 3, y0 + 3, x1 - 3, y1 - 3, G(1))
    frame_rect(a, x0 + 2, y0 + 2, x1 - 2, y1 - 2, C('gold', 2))
    for (cx, cy) in ((x0 + 2, y0 + 2), (x1 - 3, y0 + 2), (x0 + 2, y1 - 3), (x1 - 3, y1 - 3)):
        for k in range(-2, 3): rect(a, cx - (2 - abs(k)), cy + k, cx + (2 - abs(k)) + 1, cy + k + 1, C('gold', 4))

def lanes(a):
    for l, ly in enumerate(LANE_Y):
        y = ly - TOP
        rect(a, LX0, y, LX1, y + LANE_H, G(2))                      # a lane: a band of lighter felt with room around it, and nothing ruled on it
        rect(a, LX0, y + LANE_H - 1, LX1, y + LANE_H, G(1)); rect(a, LX0, y + LANE_H, LX1, y + LANE_H + 1, G(0))
        for (qx, qy) in ((LX0, y), (LX1 - 1, y), (LX0, y + LANE_H - 1), (LX1 - 1, y + LANE_H - 1)): px(a, qx, qy, G(1))
        for side, sx in enumerate(SLOT_X):                              # a place for one card a side: a dashed line in the player's color
            cl = 'cloth_blue' if side == 0 else 'cloth_red'
            sx0, sy0, sx1, sy1 = sx - 46, y + 5, sx + 46, y + LANE_H - 2
            rect(a, sx0, sy0, sx1, sy1, G(1))
            for x in range(sx0 + 3, sx1 - 4, 6): rect(a, x, sy0 + 2, x + 3, sy0 + 3, C(cl, 3)); rect(a, x, sy1 - 3, x + 3, sy1 - 2, C(cl, 3))
            for yq in range(sy0 + 5, sy1 - 6, 6): rect(a, sx0 + 2, yq, sx0 + 3, yq + 3, C(cl, 3)); rect(a, sx1 - 3, yq, sx1 - 2, yq + 3, C(cl, 3))
            for (qx, qy) in ((sx0, sy0), (sx1 - 1, sy0), (sx0, sy1 - 1), (sx1 - 1, sy1 - 1)): px(a, qx, qy, G(2))
        for yq in range(y + 4, y + LANE_H - 4, 4): px(a, MID, yq, G(1))                                  # the seam, faint where it crosses a lane

def seats(a):
    yy, xx = np.mgrid[0:H, 0:W]
    for side, sx in enumerate(SEAT_X):
        cl = 'cloth_blue' if side == 0 else 'cloth_red'
        # a framed panel where the player stands: the color of their side behind them, a gilt frame, a plinth under their feet
        x0, y1 = sx - 30, FEET - TOP + 5; y0 = y1 - 64; x1 = sx + 30
        rect(a, x0 - 1, y0 - 1, x1 + 1, y1 + 1, C('ui_walnut', 0)); rect(a, x0, y0, x1, y1, C('gold', 3)); rect(a, x0, y0, x1, y0 + 1, C('gold', 5)); rect(a, x0, y1 - 1, x1, y1, C('gold', 1))
        rect(a, x0 + 2, y0 + 2, x1 - 2, y1 - 2, C(cl, 1)); rect(a, x0 + 2, y0 + 2, x1 - 2, y0 + 4, C(cl, 0))
        m = ell_mask(W, H, sx, y0 + 30, 22, 24) & (xx > x0 + 2) & (xx < x1 - 3) & (yy > y0 + 3) & (yy < y1 - 2); a[m] = C(cl, 2)
        rect(a, x0 + 2, y1 - 9, x1 - 2, y1 - 2, C('ui_walnut', 2)); rect(a, x0 + 2, y1 - 9, x1 - 2, y1 - 8, C('ui_walnut', 4)); rect(a, x0 + 2, y1 - 3, x1 - 2, y1 - 2, C('ui_walnut', 1))
    for bx in (16, 623):                                                 # a candle in a brass dish in each far corner (its flame is the game's)
        by = 33
        sh = ell_mask(W, H, bx + 1, by + 9, 8, 2); a[sh] = G(0)
        dish = ell_mask(W, H, bx + 0.5, by + 7, 7.5, 2.5); a[dish] = C('brass', 3); a[dish & (yy >= by + 8)] = C('brass', 2); a[edge_of(dish)] = C('brass', 0)
        rect(a, bx - 2, by - 3, bx + 3, by + 7, C('ui_paper', 3)); rect(a, bx - 2, by - 3, bx - 1, by + 7, C('ui_paper', 4)); rect(a, bx + 2, by - 3, bx + 3, by + 7, C('ui_paper', 1))
        rect(a, bx - 2, by - 4, bx + 3, by - 3, C('fire', 2)); px(a, bx, by - 5, C('ui_walnut', 0))

def build():
    a = new(W, H, (0, 0, 0, 255)); table(a); lanes(a); seats(a)
    a[..., 3] = 255
    img(a).save(P('assets/ui/ring_table.png'))
    return a

if __name__ == '__main__':
    a = build(); out = os.environ.get('CF_SHEETS', '/tmp/peek_cardsframe/sheets'); os.makedirs(out, exist_ok=True)
    img(a).resize((W * 2, H * 2), Image.NEAREST).save('/tmp/ring_table.png')
    r = report(img(a), PAL, 'tile', 'ring_table'); print(report_line(r))
