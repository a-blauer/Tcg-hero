# 0.92.0 (cardsframe): the booster pack's wrapper in the Pack Sealer (assets/ui/bench.png cells pack_*, packhi_*, packmid_*, packlo_*,
# packdk_*; _0 empty, _1 with the five cards inside). The game tints each white mask with one step of the chosen foil's ramp and lays them
# in order (pack +1, packhi +2, packmid 0, packlo -1, packdk -2: src/work_crimp.gd), then draws the shop's mark in its medallion, the five
# card pips, the seams and the sheen. Drawn here: a foil pouch with crimped zigzag ends and a tear notch at the top corner, lit from the
# left with soft folds, a raised label, and a fan of three card shapes pressed into the foil behind the medallion (brief H: reads as a
# pack at a glance, not as a card back). Only these ten cells of bench.png are painted; their places and sizes are unchanged.
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art92_cardsframe_kit import *     # noqa

W, H = 128, 188
WHITE = (255, 255, 255, 255)

def masks(full):
    yy, xx = np.mgrid[0:H, 0:W]
    T = np.full((H, W), -99)                                              # the tone of each pixel: +1 base, +2 lit, 0 label, -1 shade, -2 deep
    body = (xx >= 3) & (xx <= 124) & (yy >= 4) & (yy <= 183)               # the pouch, its ends crimped in a zigzag and a tear notch at the top right
    zig = 2 - np.abs((xx % 6) - 3)
    body |= (xx >= 3) & (xx <= 124) & (yy >= 4 - zig) & (yy < 4); body |= (xx >= 3) & (xx <= 124) & (yy > 183) & (yy <= 183 + zig)
    body &= ~((yy < 12) & (np.abs(xx - 112) <= (12 - yy) * 0.45))
    T[body] = 1
    T[body & (xx <= 5)] = 2; T[body & (xx >= 118)] = -1; T[body & (xx >= 122)] = -2       # lit along the left edge, turning away on the right
    for fx in (30, 95):                                                   # two soft folds down its length
        T[body & (xx == fx) & (yy > 14) & (yy < 176)] = 2; T[body & (xx == fx + 1) & (yy > 14) & (yy < 176)] = -1
    lab = (xx >= 16) & (xx <= 111) & (yy >= 46) & (yy <= 146)             # the label, raised
    T[lab] = 0; T[lab & ((yy == 46) | (xx == 16))] = 2; T[lab & ((yy == 146) | (xx == 111))] = -1
    for ang in (-0.45, 0.45, 0.0):                                        # a fan of three card shapes pressed into it, behind the medallion
        c, s_ = math.cos(ang), math.sin(ang); cx, cy = 62, 104
        m = poly_mask(W, H, [(cx + px_ * c - py * s_, cy + px_ * s_ + py * c) for px_, py in [(-12, -38), (12, -38), (12, -2), (-12, -2)]]) & lab
        T[m] = 2; T[m & ~shrink(m, 1)] = -1; T[m & (yy > cy - 10)] = 1; T[m & ~shrink(m, 1)] = -1
    for k in range(5):                                                    # five sockets for the card pips the game lays in gold (46 + 7k, 126)
        T[ell_mask(W, H, 48 + k * 7, 128, 3, 3) & ~ell_mask(W, H, 48 + k * 7, 128, 2, 2)] = -2
    if full:                                                              # the cards inside push the foil out: a raised oblong under the label
        st = (xx >= 22) & (xx <= 105) & (yy >= 152) & (yy <= 170); T[st & (yy == 152)] = 2; T[st & (yy == 170)] = -1; T[st & (xx == 22) & (yy > 152)] = 2; T[st & (xx == 105) & (yy < 170)] = -1
    else:                                                                 # empty: the open top shows its silver lining
        T[body & (yy <= 12) & (xx >= 6) & (xx <= 121)] = -2; T[body & (yy == 13) & (xx >= 6) & (xx <= 121)] = 2
    return body, T == 2, T == 0, T == -1, T == -2

def build():
    bench = Image.open(P('assets/ui/bench.png')).convert('RGBA'); a = np.array(bench); meta = json.load(open(P('data/bench.json')))
    for full in (0, 1):
        ms = masks(bool(full))
        for name, m in zip(('pack', 'packhi', 'packmid', 'packlo', 'packdk'), ms):
            x, y, w, h = meta['%s_%d' % (name, full)]
            cell = np.zeros((h, w, 4), np.uint8); cell[m[:h, :w]] = WHITE
            a[y:y + h, x:x + w] = cell
    Image.fromarray(a, 'RGBA').save(P('assets/ui/bench.png'))
    return ms

if __name__ == '__main__':
    build()
    # a preview: the masks toned with a violet foil, as the game lays them
    ramp = 'magic_violet'; out = new(W * 2 + 8, H, (40, 36, 48, 255))
    for full in (0, 1):
        ms = masks(bool(full)); base = 2
        for m, k in zip(ms, (1, 2, 0, -1, -2)): out[:, full * (W + 8):full * (W + 8) + W][m] = C(ramp, max(0, min(4, base + k)))
    os.makedirs('/tmp/peek_cardsframe/sheets', exist_ok=True)
    sheet([('pack', img(out))], '/tmp/peek_cardsframe/sheets/pack.png', scale=2, bg=(40, 36, 48))
    print('pack written')
