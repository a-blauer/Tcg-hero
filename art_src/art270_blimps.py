# 1.17.0: the blimps at the landings were no longer than a cart, and the people who fly in them could not have got in. A blimp is a thing of its own now,
# twice as long, with a cabin somebody could stand in: cells blimp_ship_<zone>_<r|l> (nose to the right or the left) of the buildings atlas, 128 x 78,
# which src/airship.gd hangs behind its landing and lets ride up and down on the air. The landings themselves (cells blimp_dock...) are painted by
# art190_docks.py and art92_cityout_misc.py, with no ship in them.
#   python3 art270_blimps.py [cells]    paints the ships and all thirty-seven landings, and writes the atlas      look: /tmp/c.png only
import sys
from art92_cityout_kit import *
from art92_cityout_atlas import install
import art190_docks as D, art92_cityout_misc as M
W, H = 128, 78
CITY = ('wood', 'wood', 'wood_dark', 'iron', 'light_warm', 'cloth_white', 'cloth_red', 'gores', 'cloth_red', 'straw')
def ship(Z, flip=False):
    """Seen side on, nose to the right (or the left): a long envelope, blunt at the nose and drawn out at the tail, lit from the upper left whichever way it points."""
    sc = SC(W, H, 7); ground, mark, pattern, fin = Z[5], Z[6], Z[7], Z[8]; L, HH = 112, 42; cx, cy = 63.5, 28.5; X = (W - 1 - sc.xx) if flip else sc.xx; Y = sc.yy
    fx = (lambda x: W - 1 - x) if flip else (lambda x: x)
    u = (X - cx) / (L / 2.0); au = np.clip(np.abs(u), 0, 1); r = np.where(u >= 0, (1 - au ** 2.7) ** .5, (1 - au ** 1.9) ** .62) * HH / 2.0; env = (np.abs(u) < 1) & (np.abs(Y - cy) <= r); t = np.where(env, (Y - cy) / np.maximum(r, .5), 0)
    lum = -t * .66 + np.sqrt(np.clip(1 - t * t, 0, 1)) * .42 + ((-u if not flip else u) * .16)
    k = np.select([lum > .80, lum > .50, lum > .10, lum > -.28], [1.0, .80, .58, .36], .16)
    def coat(mask, ramp, lift=0.0):
        n = sc.n(sc.mat(ramp))
        for v in np.unique(k[mask]): sc.fill(mask & (k == v), ramp, int(round(1 + (n - 2) * min(1.0, max(0.0, v + lift)))))
    def poly(p): return sc.poly([(fx(x), y) for x, y in p])
    # the fins behind it: one up, one down, each with a stripe
    for s in (-1, 1):
        f = poly([(34, cy + s * 13), (4, cy + s * 27), (1, cy + s * 25), (7, cy + s * 9), (20, cy + s * 4)]) & ~env; sc.fill(f, fin, 3 if s < 0 else 2); sc.fill(f & (np.abs(X - 9 - (Y - cy) * s * .15) < 1.6), mark if mark != fin else ground, 3 if s < 0 else 2)
    # the envelope and what is painted on it
    coat(env, ground); a = np.abs(t)
    if pattern == 'gores': [coat(env & (t > q0) & (t <= q1), mark) for q0, q1 in ((-1.1, -.70), (-.24, .24), (.70, 1.1))]
    elif pattern == 'bands': coat(env & (a < .30), mark); [coat(env & (np.abs(u - q - (1 - t * t) * .05) < .035), mark) for q in (-.62, .60)]
    elif pattern == 'patches':
        for i, (px, py) in enumerate(((-.52, -.30), (-.24, .34), (.02, -.44), (.28, .20), (.52, -.24), (-.70, .30), (.20, -.02))):
            m = env & (np.abs(u - px) < .085) & (np.abs(t - py) < .26); coat(m, mark if i % 2 == 0 else fin, .06); sc.shade(m & ((np.abs(np.abs(u - px) - .08) < .010) | (np.abs(np.abs(t - py) - .235) < .035)) & ((X + Y) % 3 > 0), -1)
    elif pattern == 'spots': [coat(env & (((u - px) * 1.55 / pr) ** 2 + ((t - py) * .72 / pr) ** 2 < 1), mark, .1) for px, py, pr in ((-.58, -.12, .16), (-.34, .34, .13), (-.18, -.42, .17), (.06, .10, .19), (.30, -.38, .14), (.44, .30, .16), (.68, -.10, .13))]
    elif pattern == 'zigzag': coat(env & (np.abs(t - (np.abs(((u * 6.5) % 2) - 1) - .5) * .9) < .19), mark)
    elif pattern == 'ribs': [coat(env & (np.abs(u - q - (1 - t * t) * .06 * (1 if q > 0 else .4)) < .026), mark) for q in (-.72, -.50, -.28, -.06, .16, .38, .60)]
    for q in ((-.47, .47) if pattern != 'gores' else (-.47, 0, .47)): sc.shade(env & (np.abs(Y - cy - q * r) < .5) & (au < .93), -1)      # the seams, running to the nose and the tail
    [sc.shade(env & (np.abs(u - q - (1 - t * t) * .05 * (1 if q > 0 else .3)) < .010) & (a < .97), -1) for q in (-.38, .08, .46)]
    cap = env & (u > .90); coat(cap, 'brass'); sc.shade(env & (np.abs(u - .895) < .012), -2)
    for x, y in ((120, 27), (121, 28), (121, 29), (120, 30)): sc.px(fx(x), y, 'iron', 3)      # the ring at the nose
    f = poly([(33, cy - 1), (3, cy - 6), (0, cy), (3, cy + 6), (33, cy + 3)]); sc.fill(f, fin, 4); sc.fill(f & (Y > cy + 1), fin, 3); e = poly([(33, cy + 3), (3, cy + 6), (4, cy + 8), (34, cy + 4)]) & env; sc.shade(e, -1)      # the fin toward you, and its shade
    # ropes down to the cabin
    top = 55; g0, g1 = 39, 87
    for x0, x1 in ((30, 42), (46, 50), (78, 76), (95, 85)): y0 = int(cy + (1 - abs((x0 - cx) / (L / 2.0)) ** 2.2) ** .5 * HH / 2.0) - 1; sc.line(fx(x0), y0, fx(x1), top, Z[9], 3)
    # the cabin: a boat's hull, a room on it with windows and a door, a roof, an open stern with a rail
    hull = poly([(g0 - 3, 66), (g1 + 7, 66), (g1 + 1, 74), (g0 + 3, 74)]); sc.fill(hull, Z[0], 3); sc.shade(hull & (Y == 66), 1); sc.shade(hull & ((Y == 70) | (Y >= 73)), -1); [sc.shade(hull & (X == q) & (Y > 66) & (Y < 70), -1) for q in (46, 58, 71, 83)]
    c0, c1 = 50, 86; room = sc.rect(min(fx(c0), fx(c1)), 57, max(fx(c0), fx(c1)) + 1, 66); sc.fill(room, Z[0], 4 if sc.n(sc.mat(Z[0])) > 4 else 3); sc.shade(room & (Y == 57), -1)
    roof = poly([(c0 - 3, 57), (c1 + 4, 57), (c1 + 1, 54), (c0, 54)]); sc.fill(roof, fin, 3); sc.shade(roof & (Y <= 54), 1)
    for x in (53, 69, 78): b = min(fx(x), fx(x + 4)); sc.pane(b, 59, b + 5, 64)
    b = min(fx(61), fx(66)); sc.box(b, 58, b + 6, 66, Z[3], 2); sc.box(b + 1, 59, b + 5, 66, Z[3], 3); sc.px(b + (1 if flip else 4), 62, 'brass', 4)      # the door
    for x in range(g0 - 2, c0 - 1, 4): sc.vline(fx(x), 61, 66, Z[2], 3)
    for x in range(g0 - 3, c0 - 1): sc.px(fx(x), 60, Z[2], 4)
    sc.box(min(fx(33), fx(36)), 67, max(fx(33), fx(36)) + 1, 70, 'iron', 3); sc.vline(fx(32), 61, 76, 'steel', 4); sc.vline(fx(31), 62, 68, 'steel', 3); sc.px(fx(32), 68, 'brass', 4)      # the propeller
    b = min(fx(92), fx(94)); sc.pane(b, 60, b + 3, 63); sc.vline(fx(93), 63, 66, Z[2], 3)      # a lamp at the bow
    for x in (56, 77): sc.box(min(fx(x), fx(x + 2)), 74, max(fx(x), fx(x + 2)) + 1, 77, 'leather', 3)
    img, lit, boxes = finish(sc); return img, lit, {'glass': boxes}
SHIPS = ['blimp_ship_%s_%s' % (z, d) for z in list(D.ZONES) + ['home'] for d in 'rl']
DOCKS = D.CELLS + ['blimp_dock']
def build(cell, w, h):
    if cell.startswith('blimp_ship_'): z, d = cell[11:].rsplit('_', 1); return ship(D.ZONES.get(z, CITY), d == 'l')
    return M.blimp_dock(w, h) if cell == 'blimp_dock' else D.build(cell, w, h)
if __name__ == '__main__':
    if 'look' in sys.argv:
        im = Image.new('RGB', (128 * 3 * 4 + 50, 7 * 78 * 3), (96, 140, 84))
        for i, c in enumerate(SHIPS[::2] + ['blimp_ship_meadow_l']): t = build(c, W, H)[0].resize((W * 3, H * 3), 0); im.paste(t, (i % 4 * 396 + 5, i // 4 * 240), t)
        im.save('/tmp/c.png'); sys.exit()
    a = [q for q in sys.argv[1:]]; install([c for c in SHIPS + DOCKS if not a or c in a], build, sheet_name='blimps270', new={c: (W, H, 0, 0) for c in SHIPS if not a or c in a})
