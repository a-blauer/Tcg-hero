# 0.92.0 (cityin): the floors indoors, redrawn to the art guide: the shop's boards (planks), the carpet runner (rug), the back room's
# flagstones (workfloor) and the dark beyond a room's walls (wall_dark). Each is a 128 x 128 seamless tile laid square on the world's grid
# (World._bake lays indoor floors tile by tile from it), calm and mid value so what stands on it reads first: boards and stones with clean
# joints, two quiet tones each, a few hand-placed knots, grain and chips. No dither, no speckle. Paints only these four columns of
# assets/world/ground.png and their rim colours in data/ground.json. Run from art_src:  python3 art92_cityin_ground.py
import random
import numpy as np
from art92_common import *

S = 128
GJ = load_json('data/ground.json'); ORDER = GJ['order']
MINE = ['planks', 'rug', 'workfloor', 'wall_dark']


def ramp(n): return np.array(PAL.ramp(n), np.uint8)


def planks(seed=3):
    """Boards running across the room, 8 px wide, in planks of different lengths with staggered butt joints: three quiet tones of a warm
    brown (bark), a 2 px dark joint along the foot of each board and at each butt end (2 px reads as a gap at this size; a 1 px line
    beside a lighter one is the grain the guide forbids), and a few knots."""
    r = random.Random(seed); idx = np.zeros((S, S), int); R = 'bark'
    for b in range(S // 8):
        y0 = b * 8; x = r.randrange(0, 32); lengths = []; total = 0
        while total < S:
            L = r.choice((40, 48, 56, 64, 72)); lengths.append(L); total += L
        lengths[-1] -= total - S
        if lengths[-1] < 24: lengths[-2] += lengths[-1]; lengths.pop()
        last = -1
        for L in lengths:
            tone = r.choice([t for t in (3, 3, 4) if t != last] or [3]) if r.random() < 0.75 else r.choice((3, 4)); last = tone
            for xx in range(x, x + L): idx[y0:y0 + 6, xx % S] = tone; idx[y0 + 6:y0 + 8, xx % S] = 2
            for xx in (x + L - 2, x + L - 1): idx[y0:y0 + 6, xx % S] = 2            # the butt joint at its end
            if r.random() < 0.3 and L >= 32:                                           # a knot: a small dark oval
                kx = x + r.randrange(6, L - 8); ky = y0 + r.randrange(1, 3)
                for dx, dy in ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1)): idx[(ky + dy) % S, (kx + dx) % S] = max(2, tone - 1)
            x += L
    out = np.zeros((S, S, 4), np.uint8); out[..., :3] = ramp(R)[idx]; out[..., 3] = 255
    return Image.fromarray(out, 'RGBA')


def workfloor(seed=5):
    """Dressed flagstones, 32 px square, every other row set half a stone over, each one of three quiet tones of a warm grey stone, with
    2 px dark joints and a chipped corner here and there."""
    r = random.Random(seed); idx = np.zeros((S, S), int); R = 'stone_warm'
    for row in range(S // 32):
        y0 = row * 32; off = 0 if row % 2 == 0 else 16
        for k in range(S // 32):
            x0 = (off + k * 32) % S; tone = r.choice((2, 3, 3, 3))
            for yy in range(y0, y0 + 32):
                for xx in range(x0, x0 + 32): idx[yy % S, xx % S] = tone
            for xx in range(x0, x0 + 32): idx[(y0 + 30) % S, xx % S] = 1; idx[(y0 + 31) % S, xx % S] = 1      # the joints
            for yy in range(y0, y0 + 32): idx[yy % S, (x0 + 30) % S] = 1; idx[yy % S, (x0 + 31) % S] = 1
            if r.random() < 0.3:                                                          # a chipped corner
                for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 0), (2, 1)): idx[(y0 + dy) % S, (x0 + dx) % S] = 1
    out = np.zeros((S, S, 4), np.uint8); out[..., :3] = ramp(R)[idx]; out[..., 3] = 255
    return Image.fromarray(out, 'RGBA')


def rug():
    """A deep red carpet with a woven figure: a small solid diamond a step lighter every 16 px, with a gold heart on every other one."""
    idx = np.full((S, S), 1); gold = np.zeros((S, S), bool)
    for cy in range(0, S, 16):
        for cx in range(0, S, 16):
            sh = 8 if (cy // 16) % 2 else 0
            for d in range(-4, 4):
                w = 4 - abs(d + 0.5) + 0.5
                for x in range(int(cx + sh - w), int(cx + sh + w)): idx[(cy + d) % S, x % S] = 2
            if (cx // 16 + cy // 16) % 2 == 0:
                for (x, y) in ((cx + sh - 1, cy - 1), (cx + sh, cy - 1), (cx + sh - 1, cy), (cx + sh, cy)): gold[y % S, x % S] = True
    out = np.zeros((S, S, 4), np.uint8); out[..., :3] = ramp('cloth_red')[idx]
    out[gold, :3] = PAL.col('brass', 3); out[..., 3] = 255
    return Image.fromarray(out, 'RGBA')


def wall_dark():
    """The dark beyond a room's walls: one flat cool near-black, so the room is all there is to look at."""
    out = np.zeros((S, S, 4), np.uint8); out[..., :3] = PAL.col('ink', 1); out[..., 3] = 255
    return Image.fromarray(out, 'RGBA')


def main():
    tiles = {'planks': planks(), 'rug': rug(), 'workfloor': workfloor(), 'wall_dark': wall_dark()}
    rims = {'planks': PAL.col('bark', 1), 'rug': PAL.col('cloth_red', 0), 'workfloor': PAL.col('stone_warm', 1), 'wall_dark': None}
    gp = P('assets/world/ground.png'); im = Image.open(gp).convert('RGBA')
    for k, t in tiles.items():
        i = ORDER.index(k); im.paste(t, (i * S, 0)); print(report_line(report(t, PAL, 'tile', k)))
    im.save(gp)
    gj = load_json('data/ground.json')
    for k in MINE:
        gj['rim'][k] = ('#%02x%02x%02x' % tuple(rims[k][:3])) if rims[k] is not None else None
    save_json('data/ground.json', gj)
    big = Image.new('RGBA', (S * 2 * 4 + 24, S * 2), (40, 40, 48, 255))
    for j, k in enumerate(MINE):
        t = tiles[k]
        for a in range(2):
            for b in range(2): big.paste(t, (j * (S * 2 + 8) + a * S, b * S))
    big.resize((big.width * 2, big.height * 2), Image.NEAREST).save(os.path.join(PREVIEW, 'cityin_grounds.png'))


if __name__ == '__main__':
    main()
