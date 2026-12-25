# 1.9.0: a blimp landing of its own for each of the thirty-six stations: every zone builds with what it has (timber, driftwood, bone, basalt, crystal, ice)
# and paints its blimp its own way, and each zone's three landings are of three makes: 0 a boarded stage with a tall mast (the Landing), 1 a mound with
# a short post, the blimp pegged down with ropes and boarded by a ladder (the West Field), 2 a stair tower the blimp rides high beside (the East Field).
# Cells blimp_dock_<zone>_<0..2> of the buildings atlas, all the size and footing of blimp_dock. 1.17.0: only what is built on the ground: the ships are
# pictures of their own, twice the size (art270_blimps.py, src/airship.gd), and hang behind it.
#   python3 art190_docks.py            paints them all and writes the atlas
from art92_cityout_kit import *
from art92_cityout_atlas import install

#          deck       posts        rail         mast      light         blimp: ground, mark, pattern, fins       rope
ZONES = {
 'meadow':   ('wood',       'wood',       'wood_dark',  'wood_dark', 'light_warm',  'cloth_white', 'cloth_green',  'gores',   'cloth_yellow', 'straw'),
 'forest':   ('bark',       'bark_dark',  'bark',       'bark',      'light_warm',  'cloth_green', 'leather',      'bands',   'cloth_brown',  'straw'),
 'autumn':   ('wood_light', 'wood',       'wood',       'wood',      'light_warm',  'cloth_orange','cloth_yellow', 'patches', 'cloth_red',    'straw'),
 'coast':    ('bark_pale',  'bark_pale',  'straw',      'bark_pale', 'light_warm',  'cloth_white', 'cloth_blue',   'bands',   'cloth_navy',   'straw'),
 'swamp':    ('bark_dark',  'bark_dark',  'reed',       'bark_dark', 'light_magic', 'reed',        'cloth_brown',  'patches', 'leather',      'reed'),
 'fungal':   ('wood_dark',  'wood_dark',  'moss_fungal','copper',    'light_cool',  'cloth_purple','cloth_white',  'spots',   'cloth_pink',   'straw'),
 'steppe':   ('wood',       'wood_light', 'cloth_red',  'wood',      'light_warm',  'cloth_yellow','cloth_red',    'zigzag',  'cloth_blue',   'leather'),
 'desert':   ('sandstone',  'sandstone',  'gold',       'sandstone', 'light_warm',  'cloth_white', 'cloth_orange', 'gores',   'gold',         'gold'),
 'barrens':  ('fur_cream',  'fur_cream',  'fur_cream',  'fur_cream', 'light_magic', 'cloth_gray',  'cloth_black',  'ribs',    'cloth_black',  'leather'),
 'volcanic': ('basalt',     'basalt',     'iron',       'iron',      'ember',       'cloth_black', 'cloth_red',    'zigzag',  'cloth_orange', 'iron'),
 'crystal':  ('marble',     'marble',     'silver',     'crystal_violet','light_cool','cloth_white','cloth_purple', 'spots',   'cloth_teal',   'silver'),
 'tundra':   ('ice',        'wood_dark',  'wood_dark',  'wood_dark', 'light_warm',  'cloth_blue',  'cloth_white',  'bands',   'cloth_navy',   'fur_cream'),
}

def blimp(sc, x0, y0, L, H, Z, flip=False):
    """The airship in this zone's colours. flip: its nose to the left."""
    ground, mark, pattern, fin = Z[5], Z[6], Z[7], Z[8]
    cx = x0 + L / 2.0; cy = y0 + H / 2.0; env = sc.ell(cx, cy, L / 2.0, H / 2.0); sc.fill(env, ground, 3)
    if pattern == 'gores':
        for k in range(-3, 4):
            if k % 2: sc.fill(env & (np.abs(sc.xx - (cx + k * L / 7.0)) < L / 14.0), mark, 3)
    elif pattern == 'bands':
        sc.fill(env & (np.abs(sc.yy - cy) < H * 0.17), mark, 3)
        for s in (-1, 1): sc.fill(env & (np.abs(sc.xx - (cx + s * L * 0.36)) < 2.0), mark, 3)
    elif pattern == 'patches':
        for i, (px, py) in enumerate(((-.30, -.22), (-.06, .14), (.17, -.18), (.33, .16), (-.36, .2))):
            a, b = cx + px * L, cy + py * H; sc.fill(env & sc.rect(int(a - 4), int(b - 3), int(a + 4), int(b + 3)), mark if i % 2 == 0 else fin, 3)
            sc.fill(env & sc.rect(int(a - 4), int(b - 3), int(a + 4), int(b - 2)), mark if i % 2 == 0 else fin, 4)
    elif pattern == 'spots':
        for (px, py, r) in ((-.30, -.08, 3.2), (-.12, .22, 2.4), (.02, -.2, 3.4), (.2, .12, 3.0), (.34, -.12, 2.2)): sc.fill(env & sc.ell(cx + px * L, cy + py * H, r, r * 0.85), mark, 4)
    elif pattern == 'zigzag':
        t = np.abs(((sc.xx - x0) % 10) - 5); sc.fill(env & (np.abs(sc.yy - (cy - 2 + t)) < 2.0), mark, 3)
    elif pattern == 'ribs':
        for k in range(-3, 4): sc.fill(env & (np.abs(sc.xx - (cx + k * L / 8.0) - np.abs(sc.yy - cy) * 0.25) < 1.0), mark, 3)
    sc.shade(env & (sc.yy >= cy + H * 0.18), -1); sc.shade(env & (sc.yy < cy - H * 0.28) & (sc.xx < cx + L * 0.2), 1)
    s = 1 if not flip else -1; tx = int(x0 + L * 0.06) if not flip else int(x0 + L * 0.94)
    for f in (sc.poly([(tx + 8 * s, cy - 2), (tx - 3 * s, cy - H / 2.0 - 3), (tx + 1 * s, cy - 2)]), sc.poly([(tx + 8 * s, cy + 2), (tx - 3 * s, cy + H / 2.0 + 3), (tx + 1 * s, cy + 2)])): sc.fill(f & ~env, fin, 2)
    gx0, gx1 = int(cx - L * 0.18), int(cx + L * 0.18); gy0 = int(y0 + H) + 2
    for x in (gx0 + 2, gx1 - 3): sc.vline(x, int(y0 + H) - 1, gy0, 'wood_dark', 2)
    sc.box(gx0, gy0, gx1, gy0 + 6, 'wood', 3); sc.hline(gx0, gx1, gy0, 'wood', 4); sc.box(gx0 + 1, gy0 + 5, gx1 - 1, gy0 + 6, 'wood', 2)
    for x in range(gx0 + 2, gx1 - 3, 5): sc.pane(x, gy0 + 1, x + 3, gy0 + 4)
    return gx0, gx1, gy0

def beacon(sc, mx, y, Z):
    sc.box(mx - 2, y + 5, mx + 7, y + 8, Z[3], 3); sc.box(mx - 1, y, mx + 6, y + 5, Z[4], 2); sc.box(mx, y + 1, mx + 3, y + 3, Z[4], 3); sc.box(mx - 2, y - 2, mx + 7, y, Z[3], 3)

def deck(sc, x0, x1, y, Z, gy):
    """Boards, slabs or bones on posts, with a rail."""
    for x in range(x0 + 2, x1 - 3, 20): sc.box(x, y + 4, x + 3, gy + 1, Z[1], 2); sc.vline(x, y + 4, gy + 1, Z[1], 3)
    sc.box(x0, y, x1, y + 5, Z[0], 3); sc.hline(x0, x1, y, Z[0], 4); sc.hline(x0, x1, y + 4, Z[0], 2)
    for x in range(x0 + 7, x1, 9): sc.vline(x, y + 1, y + 4, Z[0], 2)

def stage(Z):
    w, h = 84, 80; sc = SC(w, h, 802); gy = h - 3; x0, x1 = 6, w - 6
    deck(sc, x0, x1, gy - 16, Z, gy)
    for k in range(4): sc.box(x0 + 30 - k, gy - 11 + k * 3, x0 + 40 + k, gy - 8 + k * 3, Z[0], 4 - (k % 2)); sc.hline(x0 + 30 - k, x0 + 40 + k, gy - 9 + k * 3, Z[0], 2)
    sc.hline(x0, x1, gy - 22, Z[2], 3)
    for x in range(x0, x1 + 1, 8): sc.vline(x, gy - 22, gy - 16, Z[2], 3); sc.px(x, gy - 23, Z[2], 4)
    mx = x1 - 10; sc.box(mx, 14, mx + 5, gy - 16, Z[3], 3); sc.vline(mx + 4, 14, gy - 16, Z[3], 2); sc.vline(mx, 14, gy - 16, Z[3], 4)
    for y in range(20, gy - 18, 8): sc.hline(mx, mx + 5, y, Z[3], 2)
    beacon(sc, mx, 5, Z); sc.box(mx - 1, 16, mx + 6, 19, Z[9], 3)                # and the rope round the mast that holds the nose
    img, lit, boxes = finish(sc, shadow=(w / 2.0, gy + 1.5, w / 2.0 - 4, 2.2)); return img, lit, {'glass': boxes, 'lamp': [mx + 2 - w // 2, 7 - (h - 2)]}

def field(Z):
    """The West Field: a low mound edged with stones, a short stout post, the blimp pegged down fore and aft, a ladder up to it."""
    w, h = 84, 80; sc = SC(w, h, 812); gy = h - 3; cx = w // 2
    m = sc.ell(cx, gy - 4, 37, 9) & (sc.yy <= gy + 1); sc.fill(m, 'dirt' if Z[0] not in ('ice', 'marble', 'basalt', 'sandstone', 'fur_cream') else {'ice': 'snow', 'marble': 'ground_crystal', 'basalt': 'ash', 'sandstone': 'desert', 'fur_cream': 'barrens'}[Z[0]], 3)
    sc.shade(m & (sc.yy < gy - 9), 1); sc.shade(m & (sc.yy > gy - 2), -1)
    for i, x in enumerate(range(8, w - 8, 9)):                              # stones, or whatever the zone edges things with, round the front of it
        yy = int(gy - 3 + 3.0 * np.sqrt(max(0.0, 1.0 - ((x + 3 - cx) / 37.0) ** 2))); sc.box(x, yy - 3, x + 6 + i % 2, yy + 1, 'stone' if Z[0] in ('wood', 'bark', 'wood_light', 'bark_pale', 'bark_dark', 'wood_dark') else Z[0], 3); sc.hline(x, x + 6 + i % 2, yy - 3, 'stone' if Z[0].startswith(('wood', 'bark')) else Z[0], 4)
    px = 11; sc.box(px, gy - 34, px + 6, gy - 5, Z[3], 3); sc.vline(px, gy - 34, gy - 5, Z[3], 4); sc.vline(px + 5, gy - 34, gy - 5, Z[3], 2); sc.box(px - 1, gy - 27, px + 7, gy - 24, Z[9], 3)
    beacon(sc, px, gy - 42, Z)
    sc.line(px, gy - 36, 0, 12, Z[9], 3)                                    # up to the nose
    for (a, b) in ((80, 81), (27, 24)): sc.line(a, 54, b, gy - 5, Z[9], 3); sc.box(b - 1, gy - 7, b + 2, gy - 1, Z[1], 2)      # ropes and pegs
    lx = 51                                                                 # the ladder, to the door
    for x in (lx, lx + 9): sc.vline(x, 47, gy - 4, Z[2], 3)
    for y in range(49, gy - 5, 4): sc.hline(lx, lx + 10, y, Z[2], 4)
    img, lit, boxes = finish(sc, shadow=(w / 2.0, gy + 1.5, w / 2.0 - 4, 2.2)); return img, lit, {'glass': boxes, 'lamp': [px + 2 - w // 2, gy - 40 - (h - 2)]}

def tower(Z):
    """The East Field: a stair tower with a landing at its head, and the blimp riding high beside it."""
    w, h = 84, 80; sc = SC(w, h, 822); gy = h - 3; tx0, tx1 = 50, 76; top = gy - 38
    for x in (tx0, tx1 - 4): sc.box(x, top, x + 4, gy + 1, Z[1], 2); sc.vline(x, top, gy + 1, Z[1], 3)
    for (a, b) in ((top + 6, top + 20), (top + 20, gy - 3)): sc.line(tx0 + 4, a, tx1 - 5, b, Z[1], 2); sc.line(tx1 - 5, a, tx0 + 4, b, Z[1], 3)
    for k in range(9): sc.box(24 + k * 3, gy - 2 - k * 4, 32 + k * 3, gy + 1 - k * 4, Z[0], 3 + (k % 2)); sc.hline(24 + k * 3, 32 + k * 3, gy - 2 - k * 4, Z[0], 4)      # the stair, up from the left
    for k in range(0, 9, 2): sc.vline(24 + k * 3, gy - 10 - k * 4, gy - 2 - k * 4, Z[2], 3)
    sc.line(24, gy - 10, 49, gy - 44, Z[2], 4)
    deck(sc, tx0 - 4, tx1 + 3, top, Z, top + 4); sc.hline(tx0 + 4, tx1 + 3, top - 7, Z[2], 3)
    for x in range(tx0 + 4, tx1 + 3, 7): sc.vline(x, top - 7, top, Z[2], 3)
    mx = tx1 - 5; sc.box(mx, 20, mx + 4, top, Z[3], 3); sc.vline(mx + 3, 20, top, Z[3], 2); beacon(sc, mx, 12, Z); sc.line(mx + 1, 9, mx - 1, 2, Z[9], 3)
    img, lit, boxes = finish(sc, shadow=(w / 2.0 + 8, gy + 1.5, w / 2.0 - 12, 2.2)); return img, lit, {'glass': boxes, 'lamp': [mx + 2 - w // 2, 14 - (h - 2)]}

CELLS = ['blimp_dock_%s_%d' % (z, k) for z in ZONES for k in range(3)]
def build(cell, w, h):
    z, k = cell[len('blimp_dock_'):].rsplit('_', 1); return (stage, field, tower)[int(k)](ZONES[z])
if __name__ == '__main__':
    install(CELLS, build, sheet_name='docks190', new={c: (84, 80, 4, 2) for c in CELLS})
