# 1.14.0: the Grand Card Hall, from the empty lot to the great dome: thirteen pictures, one for each stage built (src/grand_hall.gd), by day and lit.
# One building drawn once, part by part, in the city's kit (art92_cityout_kit.py); a picture shows the parts that are up, scaffolding and a crane on the
# part that comes next.
#   python3 art240_hall.py               assets/world/grand_hall_0..12(.png, _lit.png), hall_piles.png
#   python3 art240_hall.py look [n ...]  /tmp/hall_<n>.png on grass, three times the size; without a number, all of them small on /tmp/hall_all.png
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art92_cityout_kit import *
W, H = 248, 264; CX = 124; GY = 242                                       # GY: the row the walls stand on
WALL, TRIM, ROOF = 'stone_warm', 'marble', 'cloth_teal'
G0, G1 = GY - 14, GY - 58                                                 # the ground floor: from the top of the plinth to its cornice
F0, F1 = G1 - 4, G1 - 42                                                  # the second floor
CEN = (78, 170); WST = (14, 78); EST = (170, 234)
def R(): return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def ashlar(sc, x0, y0, x1, y1, seed, st=4, course=7):
    m = wall_stone(sc, x0, y0, x1, y1, WALL, st=st, course=course, block=(10, 16), seed=seed, mortar=True, eave=0); sc.shade(m & (sc.yy < y0 + 3), -1); sc.shade(m & (sc.yy < y0 + 1), -1); return m
def arch(sc, cx, y0, y1, w, key=True, sill=True, bars=True, trim=TRIM):
    """A tall window with a round head: a frame, glass, bars, a keystone."""
    h = w / 2.0; x0 = cx - w // 2; x1 = x0 + w; mx = x0 + h
    out = (sc.rect(x0 - 2, y0 + int(h), x1 + 2, y1 + 1) | sc.ell(mx - .5, y0 + h, h + 1.6, h + 1.6)) & (sc.yy <= y1); sc.fill(out, trim, 3); sc.fill(out & (sc.xx < x0), trim, 4); sc.fill(out & (sc.xx >= x1), trim, 2)
    gl = (sc.rect(x0, y0 + int(h), x1, y1) | (sc.ell(mx - .5, y0 + h, h - .4, h - .4) & (sc.yy <= y0 + h))) & (sc.yy < y1)
    sc.fill(gl, 'water', 2); sc.fill(gl & (sc.yy > (y0 + y1) / 2), 'water', 1); sc.fill(gl & ((sc.xx - x0) + (sc.yy - y0) * .7 < w * .62) & ((sc.xx - x0) + (sc.yy - y0) * .7 > w * .32), 'water', 4); sc.glass[gl] = True
    if bars:
        b = gl & (sc.xx == int(mx)); sc.fill(b, trim, 2); b = gl & ((sc.yy == y0 + int(h)) | (sc.yy == (y0 + int(h) + y1) // 2)); sc.fill(b, trim, 2)
    if key: sc.box(int(mx) - 2, y0 - 3, int(mx) + 2, y0 + 1, trim, 4); sc.vline(int(mx) + 1, y0 - 3, y0 + 1, trim, 2)
    if sill: sc.box(x0 - 3, y1 + 1, x1 + 3, y1 + 3, trim, 4); sc.hline(x0 - 3, x1 + 3, y1 + 2, trim, 2)
def column(sc, cx, y0, y1, w=7, gilt=False):
    """A round column: lit on its left, fluted, a base and a capital."""
    x0 = cx - w // 2; tone = [3, 4, 4, 3, 3, 2, 1, 1, 1][:w] if w >= 7 else [4, 4, 3, 2, 1][:w]
    for k in range(w): sc.vline(x0 + k, y0, y1, TRIM, tone[k])
    if w >= 7: sc.vline(x0 + 2, y0 + 5, y1 - 5, TRIM, 3); sc.vline(x0 + 4, y0 + 5, y1 - 5, TRIM, 2)
    for a, b, s in ((y0, 2, 4), (y0 + 2, 1, 2), (y1 - 4, 1, 4), (y1 - 3, 1, 2), (y1 - 2, 2, 4)): sc.box(x0 - 1, a, x0 + w + 1, a + b, TRIM, s); sc.px(x0 + w, a, TRIM, max(1, s - 2))
    if gilt: sc.box(x0 - 1, y0, x0 + w + 1, y0 + 2, 'gold', 4); sc.px(x0 - 1, y0, 'gold', 5); sc.box(x0, y0 + 2, x0 + w, y0 + 4, 'gold', 2)
def cornice2(sc, x0, x1, y, h=5, over=2):
    """A deep moulding with a shadow under it. y is its top row."""
    sc.box(x0 - over, y, x1 + over, y + 1, TRIM, 4); sc.box(x0 - over, y + 1, x1 + over, y + 2, TRIM, 3); sc.box(x0 - over + 1, y + 2, x1 + over - 1, y + 3, TRIM, 1)
    for x in range(x0, x1, 4): sc.box(x, y + 3, x + 2, y + h, TRIM, 3); sc.box(x + 2, y + 3, x + 4, y + h, TRIM, 1)
    sc.shade(sc.rect(x0, y + h, x1, y + h + 2), -1); sc.shade(sc.rect(x0, y + h, x1, y + h + 1), -1)
def rail(sc, x0, x1, y, h=8, post=22):
    """A stone balustrade. y is its foot."""
    for x in range(x0 + 1, x1 - 1, 4): sc.vline(x, y - h + 2, y - 1, TRIM, 4); sc.vline(x + 1, y - h + 2, y - 1, TRIM, 2); sc.px(x, y - h // 2, TRIM, 3)
    sc.box(x0, y - h, x1, y - h + 1, TRIM, 4); sc.box(x0, y - h + 1, x1, y - h + 2, TRIM, 2); sc.box(x0, y - 1, x1, y, TRIM, 3)
    n = max(1, round((x1 - x0) / post))
    for k in range(n + 1): x = min(x1 - 4, x0 + round((x1 - x0 - 4) * k / n)); sc.box(x, y - h - 1, x + 4, y, TRIM, 3); sc.vline(x, y - h - 1, y, TRIM, 4); sc.vline(x + 3, y - h, y, TRIM, 1); sc.hline(x, x + 4, y - h - 1, TRIM, 4)
def round_(sc, mask, cx, half, ramp, lo, hi, bias=0.):
    """A drum or a dome's band seen from the front: lit left of middle, falling away to the right."""
    n = hi - lo; u = (sc.xx - cx + .5) / max(1., half); d = np.sqrt(np.clip(1 - u * u, 0, 1)) * .62 - u * .55 + bias; s = np.clip(np.round(lo + d * (n + .5)), lo, hi).astype(int)
    for k in range(lo, hi + 1): sc.fill(mask & (s == k), ramp, k)
def dome(sc, cx, base, rx, ry, ramp=ROOF, ribs=9, gilt=False):
    """Copper plates over ribs: a half sphere."""
    m = sc.ell(cx - .5, base, rx, ry) & (sc.yy < base); v = np.clip((base - sc.yy - .5) / ry, 0, 1); half = np.maximum(.5, rx * np.sqrt(1 - v * v)); u = np.clip((sc.xx - cx + .5) / half, -1, 1); nx = u * np.sqrt(1 - v * v); nz = np.sqrt(np.clip(1 - nx * nx - v * v, 0, 1))
    d = -nx * .52 + v * .62 + nz * .52; s = np.clip(np.round(1 + d * 3.1), 1, 4).astype(int)
    for k in range(1, 5): sc.fill(m & (s == k), ramp, k)
    th = np.arcsin(u)
    for k in range(ribs):
        t = (k + .5) / ribs * math.pi - math.pi / 2; r = m & (np.abs((th - t) * half * np.maximum(.25, np.cos(t))) < .62) & (v < .93)
        if gilt and k % 2 == 0: sc.fill(r, 'gold', 4); sc.shade(r & (u > .35), -1); sc.shade(np.roll(r, 1, 1) & m & ~r, -1)
        else: sc.shade(r, 1); sc.shade(np.roll(r, 1, 1) & m & ~r, -1)
    for y in range(int(base) - 7, int(base - ry), -7): sc.shade(m & (sc.yy == y) & (np.abs(u) < .97), -1)
    return m
def finial(sc, x, y, h=9):
    sc.box(x - 1, y - h + 4, x + 1, y, 'gold', 3); sc.vline(x - 1, y - h + 4, y, 'gold', 5); sc.fill(sc.ell(x - .5, y - h + 3, 2.4, 2.4), 'gold', 4); sc.px(x - 1, y - h + 2, 'gold', 5); sc.vline(x - 1, y - h - 2, y - h + 1, 'gold', 5); sc.vline(x, y - h - 2, y - h + 1, 'gold', 3)
def card_mark(sc, cx, cy, w=9, h=13):
    """The Hall's sign: a gold card with a star on it."""
    x0, y0 = cx - w // 2, cy - h // 2; sc.box(x0, y0, x0 + w, y0 + h, 'gold', 4); sc.hline(x0, x0 + w, y0, 'gold', 5); sc.vline(x0, y0, y0 + h, 'gold', 5); sc.vline(x0 + w - 1, y0, y0 + h, 'gold', 2); sc.hline(x0, x0 + w, y0 + h - 1, 'gold', 2); sc.box(x0 + 2, y0 + 2, x0 + w - 2, y0 + h - 2, 'cloth_navy', 2)
    c = [(0, -2), (0, -1), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (0, 1), (-1, 1), (1, 1), (-2, 2), (2, 2)] if w >= 9 else [(0, -1), (-1, 0), (0, 0), (1, 0), (0, 1)]
    for a, b in c: sc.px(cx + a, cy + b, 'gold', 5)
def banner2(sc, x, y, w, h, col='cloth_navy'):
    sc.hline(x - 1, x + w + 1, y - 1, 'gold', 4); m = sc.rect(x, y, x + w, y + h) & ~sc.poly([(x - 1, y + h + 1), (x + w / 2, y + h - w / 2 - .5), (x + w + 1, y + h + 1)]); sc.fill(m, col, 2); sc.fill(m & (sc.xx < x + 2), col, 3); sc.fill(m & (sc.xx >= x + w - 2), col, 1)
    sc.fill(m & ((sc.yy == y + 1)), 'gold', 3); card_mark(sc, x + w // 2, y + h // 2 - 1, 5, 7)

# ------------------------------------------------------------------------------------------- the parts
def lot(sc, k):
    """The bare ground: k 0 a grassy lot with a painted board, 1 dug and staked out."""
    r = random.Random(4)
    if k == 0:                                                           # worn earth, a few clumps of long grass, a rope round it
        m = sc.poly([(26, 184), (90, 178), (170, 180), (226, 186), (234, 210), (226, 236), (130, 243), (24, 238), (14, 212)]); f = np.sin(sc.xx * .23) * 2.2 + np.sin(sc.yy * .5 + sc.xx * .09) * 2; m = m & (sc.yy > 183 + f) & (sc.yy < 238 + f) & (sc.xx > 18 + f) & (sc.xx < 230 + f); sc.fill(m, 'dirt', 5)
        for i in range(120): x, y = r.randrange(18, 226), r.randrange(186, 240); sc.shade(m & sc.rect(x, y, x + r.randrange(4, 12), y + r.randrange(1, 3)), r.choice([-1, 1]))
        for x, y in ((40, 200), (66, 232), (92, 236), (186, 204), (208, 230), (160, 236), (34, 222), (216, 196), (120, 238), (62, 194)):
            for a in range(-5, 6): h = 8 - abs(a) + r.randrange(0, 4); sc.vline(x + a, y - h, y + 1, 'grass_meadow', 3 + (a % 3 == 0) + (a < 0)); sc.px(x + a, y - h, 'grass_meadow', 6)
            if r.random() < .6: sc.box(x - 1, y - 9, x + 2, y - 7, r.choice(['petal_yellow', 'petal_white', 'petal_red']), 4)
        for x, y in ((52, 214), (176, 224), (200, 214), (146, 232)): sm = sc.ell(x, y, 5, 3.4); round_(sc, sm, x, 5, 'stone', 2, 5)
        for y, xs in ((186, (22, 74, 172, 224)), (242, (16, 72, 176, 232))):
            for x in xs: sc.box(x, y - 13, x + 3, y + 1, 'wood', 3); sc.vline(x, y - 13, y + 1, 'wood', 5); sc.vline(x + 2, y - 12, y + 1, 'wood', 1)
            for q in ((xs[0], xs[1]), (xs[2], xs[3])):
                for x in range(q[0] + 3, q[1]): t = (x - q[0]) / (q[1] - q[0]); d = int(round(math.sin(t * math.pi) * 4)); sc.px(x, y - 11 + d, 'straw', 4); sc.px(x, y - 10 + d, 'straw', 2)
    else:
        m = sc.poly([(20, 186), (228, 184), (236, 204), (232, 236), (16, 238), (12, 208)]); f = np.sin(sc.xx * .31) * 1.6 + np.sin(sc.yy * .4 + sc.xx * .07) * 1.5; m = m & (sc.yy > 185 + f * .6) & (sc.yy < 236 + f); sc.fill(m, 'dirt', 4)
        for i in range(150): x, y = r.randrange(16, 228), r.randrange(190, 234); sc.shade(m & sc.rect(x, y, x + r.randrange(3, 9), y + r.randrange(1, 3)), r.choice([-1, -1, 1]))
        for x0, x1, y0, y1 in ((28, 220, 196, 203), (28, 220, 223, 230), (28, 36, 196, 230), (212, 220, 196, 230), (82, 89, 196, 230), (160, 167, 196, 230)):      # the trenches
            t = sc.rect(x0, y0, x1, y1); sc.fill(t, 'soil', 1); sc.fill(t & (sc.yy < y0 + 2), 'soil', 0 + 1); sc.fill(t & (sc.yy >= y1 - 2), 'dirt', 3); sc.fill(sc.rect(x0 - 1, y1, x1 + 1, y1 + 1), 'dirt', 6)
        for cx, cy, w, h in ((52, 192, 30, 13), (196, 214, 26, 12), (124, 215, 24, 11)): hm = sc.ell(cx, cy, w / 2, h) & (sc.yy <= cy); round_(sc, hm, cx, w / 2, 'dirt', 2, 6); [sc.shade(hm & sc.rect(cx - w // 2 + r.randrange(w), cy - r.randrange(h), cx, cy), 0) for _ in range(2)]
        sc.fill(sc.poly([(56, 176), (59, 175), (66, 192), (63, 193)]), 'wood', 4); sc.box(61, 188, 69, 196, 'iron', 3); sc.box(61, 188, 63, 196, 'iron', 5)      # a spade in the earth
        for x in (24, 78, 124, 170, 224):                                # stakes and string
            for y in (190, 236): sc.box(x, y - 11, x + 3, y + 1, 'wood_light', 3); sc.vline(x, y - 11, y + 1, 'wood_light', 4); sc.hline(x, x + 3, y - 11, 'cloth_red', 3); sc.hline(x, x + 3, y - 10, 'cloth_red', 2)
        for y in (181, 227):
            for x in range(27, 224): sc.px(x, y + (1 if (x - 24) % 50 in range(12, 38) else 0), 'cloth_white', 3)
        lumber(sc, 170, 176, 50, 4); blocks(sc, 22, 176, 4)
def board(sc, x=92, y=150):
    """The painted board: what will stand here one day."""
    for a in (x + 6, x + 54): sc.box(a, y + 38, a + 4, y + 62, 'wood', 3); sc.vline(a, y + 38, y + 62, 'wood', 4); sc.vline(a + 3, y + 38, y + 62, 'wood', 1)
    sc.box(x, y, x + 64, y + 42, 'wood', 2); sc.box(x + 1, y + 1, x + 63, y + 2, 'wood', 5); sc.box(x + 3, y + 3, x + 61, y + 39, 'ui_paper', 3); sc.box(x + 3, y + 3, x + 61, y + 28, 'water', 6); sc.box(x + 3, y + 26, x + 61, y + 30, 'grass_meadow', 5)
    cx = x + 32; sc.box(cx - 20, y + 18, cx + 20, y + 27, 'marble', 3); sc.box(cx - 20, y + 18, cx + 20, y + 19, 'marble', 4); sc.fill(sc.poly([(cx - 10, y + 18), (cx, y + 13), (cx + 10, y + 18)]), 'marble', 4); sc.fill(sc.ell(cx - .5, y + 14, 6, 6) & (sc.yy < y + 14), 'cloth_teal', 3); sc.vline(cx - 1, y + 5, y + 8, 'gold', 4)
    for k in range(-18, 19, 5): sc.vline(cx + k, y + 20, y + 26, 'water', 2)
    sc.box(cx - 3, y + 21, cx + 2, y + 27, 'cloth_navy', 2)
    for i, w in enumerate((44, 30)): sc.box(cx - w // 2, y + 32 + i * 4, cx + w // 2, y + 33 + i * 4, 'ink', 2)      # what it says, too small to read
def lumber(sc, x, y, w, n):
    for r_ in range(n):
        for k in range(n - r_): a = x + k * 0 + r_ * 3; b = y - r_ * 5; sc.box(a, b - 5, a + w - r_ * 6, b, 'wood', 3); sc.hline(a, a + w - r_ * 6, b - 5, 'wood', 5); sc.hline(a, a + w - r_ * 6, b - 1, 'wood', 1); sc.box(a + w - r_ * 6 - 3, b - 4, a + w - r_ * 6, b - 1, 'wood_light', 4)
def blocks(sc, x, y, n):
    for r_ in range(2):
        for k in range(n - r_ * 2): a = x + k * 14 + r_ * 12; b = y - r_ * 9; sc.box(a, b - 9, a + 13, b, WALL, 4); sc.box(a, b - 9, a + 13, b - 7, WALL, 5); sc.vline(a + 12, b - 8, b, WALL, 2); sc.hline(a, a + 13, b - 1, WALL, 2)
def base(sc, done):
    """The plinth, and the front steps with their two side blocks."""
    x0, x1 = 8, 240; m = wall_stone(sc, x0, G0, x1, GY + 2, 'stone', st=3, course=8, block=(14, 22), seed=5, mortar=True, eave=0); sc.box(x0 - 2, G0 - 2, x1 + 2, G0, TRIM, 4); sc.box(x0 - 2, G0, x1 + 2, G0 + 1, TRIM, 2); sc.box(x0 - 2, GY, x1 + 2, GY + 2, 'stone', 2); sc.shade(m & (sc.yy < G0 + 3), -1)
    if not done: sc.fill(sc.rect(x0, G0 - 8, x1, G0 - 2), WALL, 3); sc.fill(sc.rect(x0, G0 - 8, x1, G0 - 7), WALL, 5)
    for k in range(6):                                                   # the steps, each wider and nearer
        a = 84 - k * 1; b = 164 + k * 1; y = G0 - 2 + k * 4; sc.box(a, y, b, y + 2, TRIM, 4); sc.box(a, y + 2, b, y + 4, TRIM, 2 if k < 5 else 1); sc.box(b - 10, y, b, y + 2, TRIM, 3)
    for x in (70, 166):
        sc.box(x, G0 - 6, x + 13, GY + 12, TRIM, 3); sc.box(x, G0 - 6, x + 13, G0 - 4, TRIM, 4); sc.vline(x, G0 - 6, GY + 12, TRIM, 4); sc.box(x + 10, G0 - 4, x + 13, GY + 12, TRIM, 1); sc.box(x + 3, G0 + 1, x + 9, GY + 8, TRIM, 2)
def lamp(sc, x, y):
    sc.box(x - 1, y - 20, x + 1, y, 'iron', 2); sc.vline(x - 1, y - 20, y, 'iron', 4); sc.box(x - 3, y - 2, x + 3, y, 'iron', 2); sc.box(x - 3, y - 29, x + 3, y - 20, 'iron', 2); g = sc.rect(x - 2, y - 28, x + 2, y - 21); sc.fill(g, 'light_warm', 1); sc.fill(g & (sc.xx < x), 'light_warm', 2); sc.glass[g] = True; sc.glow[g] = 3; sc.fill(sc.poly([(x - 4, y - 29), (x - .5, y - 33), (x + 3, y - 29)]), 'iron', 3)
def center1(sc, gilt):
    """The ground floor of the middle, its doors, and the columns in front."""
    x0, x1 = CEN; ashlar(sc, x0, G1, x1, G0 - 2, 11, st=3); sc.shade(sc.rect(x0, G1, x1, G1 + 12), -1); sc.shade(sc.rect(x0, G1, x1, G1 + 6), -1)      # in the shade of the porch
    for cx in (93, 155): arch(sc, cx, G1 + 12, G0 - 9, 12)
    m = sc.rect(110, G1 + 16, 138, G0 - 2) | (sc.ell(CX - .5, G1 + 18, 14, 11) & (sc.yy < G1 + 19)); big = sc.rect(107, G1 + 17, 141, G0 - 2) | (sc.ell(CX - .5, G1 + 18, 17, 14) & (sc.yy < G1 + 19)); sc.fill(big, TRIM, 3); sc.fill(big & (sc.xx < 110), TRIM, 4); sc.fill(big & (sc.xx >= 139), TRIM, 1)
    sc.fill(m, 'cloth_navy', 2); fan = m & (sc.yy < G1 + 18); sc.fill(fan, 'water', 3); sc.glass[fan] = True
    for t in (-2, -1, 0, 1, 2): sc.fill(fan & (np.abs((sc.xx - CX + .5) - t * (G1 + 20 - sc.yy) * .75) < .6), 'gold', 3)
    for x in (111, 125): sc.box(x, G1 + 19, x + 12, G0 - 2, 'cloth_navy', 3); sc.box(x + 2, G1 + 21, x + 10, G1 + 28, 'cloth_navy', 1); sc.box(x + 2, G1 + 31, x + 10, G0 - 5, 'cloth_navy', 1); sc.vline(x, G1 + 19, G0 - 2, 'cloth_navy', 4); g = sc.rect(x + 3, G1 + 22, x + 9, G1 + 27); sc.fill(g, 'water', 3); sc.glass[g] = True
    sc.vline(123, G1 + 19, G0 - 2, 'gold', 3); sc.vline(124, G1 + 19, G0 - 2, 'gold', 2); sc.box(120, G1 + 30, 122, G1 + 33, 'gold', 5); sc.box(126, G1 + 30, 128, G1 + 33, 'gold', 5); sc.hline(110, 138, G1 + 18, 'gold', 4)
    sc.box(111, G0 - 3, 137, G0 - 2, 'cloth_red', 2)
    for cx in (82, 102, 146, 166): column(sc, cx, G1 + 5, G0 - 2, 7, gilt)
    for k in range(6): sc.box(106 + 0, G0 - 2 + k * 4, 142, G0 - 1 + k * 4, 'cloth_red', 3); sc.box(106, G0 - 1 + k * 4, 142, G0 + 2 + k * 4, 'cloth_red', 2 if k < 5 else 1); sc.vline(106, G0 - 2 + k * 4, G0 + 2 + k * 4, 'gold', 3); sc.vline(141, G0 - 2 + k * 4, G0 + 2 + k * 4, 'gold', 2)      # the red carpet
    sc.box(x0 - 2, G1 - 3, x1 + 2, G1 + 5, TRIM, 3); sc.box(x0 - 2, G1 - 3, x1 + 2, G1 - 2, TRIM, 4); sc.box(x0 - 2, G1 + 3, x1 + 2, G1 + 5, TRIM, 2); cornice2(sc, x0, x1, G1 - 6, 4, 4)
    sc.box(CX - 26, G1 - 1, CX + 26, G1 + 3, 'cloth_navy', 1)            # its name, in gold, too small to read
    for i, w in enumerate((3, 2, 4, 2, 3, 0, 4, 3, 2, 3, 0, 3, 2, 4, 3)):
        if w: sc.box(CX - 24 + i * 3 + 1, G1, CX - 24 + i * 3 + 3, G1 + 2, 'gold', 4 + (i % 2))
def wing1(sc, side):
    x0, x1 = WST if side < 0 else EST; ashlar(sc, x0, G1, x1, G0 - 2, 21 + side); mid = (x0 + x1) // 2
    if side < 0:                                                         # the vault: a round steel door in the wall, bars on its windows
        for cx in (x0 + 12, x1 - 12):
            arch(sc, cx, G1 + 13, G0 - 10, 10, bars=False)
            for a in (-3, 0, 3): sc.vline(cx + a - 1, G1 + 13 + abs(a) // 2, G0 - 10, 'iron', 2)
        cy = G1 + 28; sc.fill(sc.ell(mid - .5, cy, 14, 14), TRIM, 3); sc.fill(sc.ell(mid - .5, cy, 14, 14) & (sc.xx + sc.yy > mid + cy + 6), TRIM, 1); round_(sc, sc.ell(mid - .5, cy, 12, 12), mid, 12, 'steel', 1, 5); sc.fill(sc.ell(mid - .5, cy, 8.6, 8.6), 'iron', 1); round_(sc, sc.ell(mid - .5, cy, 7.6, 7.6), mid, 8, 'steel', 2, 5)
        for a in range(8): t = a * math.pi / 4; sc.box(mid + math.cos(t) * 10.2 - 1, cy + math.sin(t) * 10.2 - 1, mid + math.cos(t) * 10.2 + 1, cy + math.sin(t) * 10.2 + 1, 'gold', 4)
        for a in range(4): t = a * math.pi / 2 + .5; sc.line(mid, cy, mid + math.cos(t) * 6, cy + math.sin(t) * 6, 'gold', 3)
        sc.fill(sc.ell(mid - .5, cy, 2.4, 2.4), 'gold', 5)
    else:                                                                # the school: three wide windows, a slate board by them
        for cx in (x0 + 13, mid, x1 - 13): arch(sc, cx, G1 + 13, G0 - 10, 12)
        sc.box(mid - 10, G1 + 5, mid + 10, G1 + 10, 'wood_dark', 2); sc.box(mid - 9, G1 + 6, mid + 9, G1 + 9, 'slate', 1)
        for a in (-6, -1, 4): sc.hline(mid + a, mid + a + 3, G1 + 7, 'cloth_white', 4)
    out = x0 if side < 0 else x1 - 5; quoins(sc, out, G1 + 4, G0 - 2, TRIM, 3, 5)
    sc.shade(sc.rect(x1 - 6, G1, x1, G0 - 2) if side < 0 else sc.rect(x0, G1, x0 + 8, G0 - 2), -1)      # where the middle stands forward of it
    cornice2(sc, x0, x1, G1 - 4, 5, 2 if side else 0)
def flat(sc, x0, x1, y): sc.box(x0, y - 3, x1, y, 'slate', 3); sc.hline(x0, x1, y - 3, 'slate', 4)
def floor2(sc, part):
    x0, x1 = {0: CEN, -1: WST, 1: EST}[part]; ashlar(sc, x0, F1, x1, F0 - 1, 31 + part)
    if part == 0:
        sc.box(x0, F0 - 3, x1, F0 - 1, TRIM, 3)
        for cx in (91, 157): arch(sc, cx, F1 + 9, F0 - 8, 12)
        for cx in (113, 124, 135): arch(sc, cx, F1 + 7, F0 - 4, 9, sill=False, key=False)
        for x in (80, 100, 144, 164): sc.box(x, F1 + 3, x + 5, F0 - 1, TRIM, 3); sc.vline(x, F1 + 3, F0 - 1, TRIM, 4); sc.vline(x + 4, F1 + 3, F0 - 1, TRIM, 1); sc.box(x - 1, F1 + 3, x + 6, F1 + 5, TRIM, 4)
        rail(sc, x0 - 1, x1 + 1, F0, 8, 23)
    else:
        for cx in (x0 + 13, (x0 + x1) // 2, x1 - 13): arch(sc, cx, F1 + 9, F0 - 7, 11)
        quoins(sc, x0 if part < 0 else x1 - 5, F1 + 4, F0 - 1, TRIM, 3, 5); sc.shade(sc.rect(x1 - 5, F1, x1, F0) if part < 0 else sc.rect(x0, F1, x0 + 7, F0), -1)
    cornice2(sc, x0, x1, F1 - 3, 5, 2)
def roofs(sc, gilt):
    """The great roof, and the carved gable over the middle."""
    y = F1 - 3
    for (x0, x1), s in ((WST, -1), (EST, 1)):
        roof_front(sc, x0 - 3, x1 + 3, y - 1, y - 23, ROOF, 3, kind='slate', shape='hip', inset=13, seed=5 + s, fascia='gold'); mid = (x0 + x1) // 2
        for cx in (mid - 13, mid + 13):                                  # dormers with round heads
            sc.box(cx - 5, y - 13, cx + 5, y - 3, TRIM, 3); sc.fill(sc.ell(cx - .5, y - 13, 5.4, 5) & (sc.yy < y - 12), TRIM, 4); sc.vline(cx + 4, y - 13, y - 3, TRIM, 1); g = sc.rect(cx - 3, y - 12, cx + 3, y - 4) | (sc.ell(cx - .5, y - 12, 3, 3) & (sc.yy < y - 11)); sc.fill(g, 'water', 2); sc.glass[g] = True; sc.vline(cx, y - 14, y - 4, TRIM, 2)
    x0, x1 = CEN; roof_front(sc, x0 - 2, x1 + 2, y - 1, y - 34, ROOF, 3, kind='slate', shape='hip', inset=20, seed=9, fascia='gold')
    a, b, top = x0 - 5, x1 + 5, y - 31; tri = sc.poly([(a, y + 1), (CX, top), (b, y + 1)]); sc.fill(tri, TRIM, 4); inn = sc.poly([(a + 11, y - 2), (CX, top + 6), (b - 11, y - 2)]); sc.fill(inn, 'cloth_navy', 1); sc.fill(inn & (sc.yy > y - 5), 'cloth_navy', 2)
    for (px_, py) in AK.line_pts(a, y, CX, top): sc.px(px_, py, TRIM, 4); sc.px(px_, py + 1, TRIM, 3); sc.px(px_, py + 3, TRIM, 2)
    for (px_, py) in AK.line_pts(CX, top, b, y): sc.px(px_, py, TRIM, 3); sc.px(px_, py + 1, TRIM, 2); sc.px(px_, py + 3, TRIM, 1)
    sc.box(a - 1, y - 1, b + 1, y + 1, TRIM, 4); sc.box(a, y + 1, b, y + 2, TRIM, 1)
    card_mark(sc, CX, y - 12, 9, 13)                                     # cards fanned out in gold, a leaf spray either side
    for s in (-1, 1):
        for k in range(3):
            t = s * (.34 + k * .32); ux, uy = math.sin(t), -math.cos(t); bx, by = CX + s * 6, y - 5
            for q in range(3, 13 - k): 
                for w in (-1, 0, 1): sc.px(bx + ux * q + uy * w * -1, by + uy * q + ux * w, TRIM, 4 if w * s < 0 else 3 if w == 0 else 2) if q else None
        for k in range(8): x = CX + s * (17 + k * 2); yy = y - 4 - (k % 3 == 0) - (k < 4); sc.box(x, yy, x + 2, yy + 2, 'gold', 4 if k % 2 else 3)
    if gilt: finial(sc, CX, top + 1, 8)
    for x in (a + 2, b - 2): sc.box(x - 3, y - 8, x + 3, y - 1, TRIM, 3); sc.vline(x - 3, y - 8, y - 1, TRIM, 4); sc.vline(x + 2, y - 8, y - 1, TRIM, 1); sc.fill(sc.ell(x - .5, y - 11, 3, 3.6), 'gold' if gilt else TRIM, 4); sc.px(x - 2, y - 13, 'gold' if gilt else TRIM, 4)
def tower(sc):
    """The bell tower, over the west wing."""
    x0, x1 = 20, 50; b, t = F1 - 6, F1 - 80; cx = (x0 + x1) // 2; ashlar(sc, x0, t, x1, b, 44); quoins(sc, x0, t, b, TRIM, 4, 5); quoins(sc, x1 - 4, t, b, TRIM, 2, 4); sc.shade(sc.rect(x1 - 7, t, x1, b), -1)
    sc.box(x0 - 2, b - 3, x1 + 2, b, TRIM, 3); sc.hline(x0 - 2, x1 + 2, b - 3, TRIM, 4)
    clock(sc, cx, t + 45, 6); cornice2(sc, x0, x1, t + 32, 5, 2)
    for x in (cx - 7, cx + 7): m = sc.rect(x - 4, t + 11, x + 4, t + 30) | (sc.ell(x - .5, t + 11, 4, 4) & (sc.yy < t + 12)); o = sc.rect(x - 6, t + 9, x + 6, t + 32) | (sc.ell(x - .5, t + 10, 6, 6) & (sc.yy < t + 11)); sc.fill(o & ~m, TRIM, 3); sc.fill(m, 'ink', 1); sc.fill(m & (sc.yy > t + 26), 'slate', 2)
    for x in (cx - 7, cx + 7):                                           # two bells
        sc.vline(x, t + 9, t + 14, 'wood_dark', 2); bm = sc.poly([(x - 2, t + 13), (x + 1, t + 13), (x + 2, t + 19), (x + 3.6, t + 22), (x - 4, t + 22), (x - 3, t + 19)]); round_(sc, bm, x, 4, 'gold', 2, 5); sc.hline(x - 4, x + 4, t + 22, 'gold', 5); sc.hline(x - 4, x + 4, t + 23, 'gold', 2); sc.px(x - 1, t + 24, 'gold', 3); sc.px(x, t + 24, 'gold', 1)
    cornice2(sc, x0, x1, t - 4, 5, 3); y = t - 4                         # its roof: a steep spire
    left = sc.poly([(x0 - 3, y), (cx, y - 38), (cx + 4, y)]); right = sc.poly([(cx + 4, y), (cx, y - 38), (x1 + 3, y)]); cover(sc, left, ROOF, 3, 'slate', 3); cover(sc, right & ~left, ROOF, 1, 'slate', 4, marks=False); 
    for (px_, py) in AK.line_pts(cx, y - 38, cx + 4, y): sc.px(px_, py, ROOF, 4)
    sc.hline(x0 - 3, x1 + 3, y, 'gold', 3); finial(sc, cx, y - 35, 9)
def stars(sc):
    """The observatory, over the east wing: a round drum and a copper dome with its shutter open."""
    cx = 206; b = F1 - 6; m = sc.rect(cx - 22, b - 24, cx + 22, b); round_(sc, m, cx, 23, WALL, 2, 5); [sc.shade(m & (sc.yy == b - k), -1) for k in (7, 14, 21)]
    for x in (-13, 0, 13): arch(sc, cx + x, b - 19, b - 5, 7, key=False, sill=False, bars=False)
    sc.box(cx - 24, b - 27, cx + 24, b - 24, TRIM, 3); sc.hline(cx - 24, cx + 24, b - 27, TRIM, 4); sc.hline(cx - 23, cx + 23, b - 24, TRIM, 1); sc.box(cx - 24, b - 3, cx + 24, b, TRIM, 3)
    base_ = b - 27; dome(sc, cx, base_, 22, 24, 'copper', ribs=8); sc.box(cx - 23, base_ - 2, cx + 23, base_, 'gold', 3); sc.hline(cx - 23, cx + 23, base_ - 2, 'gold', 5)
    sl = sc.poly([(cx + 1, base_ - 24), (cx + 7, base_ - 23), (cx + 14, base_ - 3), (cx + 4, base_ - 3)]); sc.fill(sl, 'cloth_navy', 1); sc.glass[sl & (sc.yy > base_ - 12)] = True; [sc.px(x_, y_, 'copper', 4) for x_, y_ in AK.line_pts(cx, base_ - 24, cx + 3, base_ - 3)]
    ax, ay, bx, by = cx + 6, base_ - 9, cx + 21, base_ - 33; L = math.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / L, (by - ay) / L      # the telescope: a brass tube in two lengths
    al = (sc.xx + .5 - ax) * ux + (sc.yy + .5 - ay) * uy; ac = -(sc.xx + .5 - ax) * uy + (sc.yy + .5 - ay) * ux
    for lo, hi, w in ((0, 17, 3.6), (15, L, 2.7)):
        tb = (al >= lo) & (al < hi) & (np.abs(ac) < w); sc.fill(tb, 'brass', 3); sc.fill(tb & (ac < -w * .3), 'brass', 5); sc.fill(tb & (ac > w * .4), 'brass', 1)
        for e in (lo, hi - 2): r = (al >= e) & (al < e + 2) & (np.abs(ac) < w + 1); sc.fill(r, 'gold', 4); sc.fill(r & (ac > 0), 'gold', 2)
    sc.fill(sc.ell(cx - 6, base_ - 23, 2, 2), 'gold', 4)
def great(sc):
    """The great dome: a ring of columns, ribs of gold, a lantern on top, and the flags out."""
    b = F1 - 26; m = sc.rect(CX - 33, b - 26, CX + 33, b); round_(sc, m, CX, 34, WALL, 2, 5); sc.box(CX - 37, b - 4, CX + 37, b, TRIM, 3); sc.hline(CX - 37, CX + 37, b - 4, TRIM, 4); sc.hline(CX - 36, CX + 36, b - 1, TRIM, 1)
    for k in range(7):
        t = (k - 3) / 3.6; x = CX + math.sin(t * 1.25) * 30
        if k < 7 and abs(k - 3) < 3.5: arch(sc, int(x), b - 21, b - 5, [5, 7, 8, 9, 8, 7, 5][k], key=False, sill=False, bars=False)
    for k in range(8): x = int(CX + math.sin((k - 3.5) / 3.6 * 1.25) * 33); column(sc, x, b - 25, b - 3, 4, True)
    sc.box(CX - 36, b - 31, CX + 36, b - 25, TRIM, 3); sc.hline(CX - 36, CX + 36, b - 31, TRIM, 4); sc.box(CX - 35, b - 27, CX + 35, b - 25, 'gold', 3); sc.hline(CX - 35, CX + 35, b - 27, 'gold', 5); round_(sc, sc.rect(CX - 34, b - 30, CX + 34, b - 28), CX, 36, TRIM, 2, 4)
    dome(sc, CX, b - 31, 34, 40, ROOF, ribs=9, gilt=True); y = b - 68
    sc.box(CX - 8, y - 1, CX + 8, y + 2, 'gold', 3); sc.hline(CX - 8, CX + 8, y - 1, 'gold', 5); g = sc.rect(CX - 5, y - 11, CX + 5, y - 1); sc.fill(g, 'light_warm', 1); sc.fill(g & (sc.xx < CX - 1), 'light_warm', 2); sc.glass[g] = True; sc.glow[g] = 3
    for x in (-6, -2, 2, 5): sc.vline(CX + x, y - 11, y - 1, TRIM, 4 if x < 0 else 2)
    sc.box(CX - 7, y - 13, CX + 7, y - 11, 'gold', 4); dome(sc, CX, y - 13, 6, 7, 'gold', ribs=3); finial(sc, CX, y - 18, 7)
def pole(sc, x, y, h, cloth):
    sc.vline(x, y - h, y, 'iron', 4); sc.vline(x + 1, y - h, y, 'iron', 2); sc.box(x, y - h - 2, x + 2, y - h, 'gold', 5)
    for k in range(17):
        d = int(round(math.sin(k * .5) * 1.4))
        for a in range(9): sc.px(x + 2 + k, y - h + 1 + a + d, cloth, 3 + (math.sin(k * .5 + .8) > .5) - (math.sin(k * .5 + .8) < -.4)) if not (k > 12 and abs(a - 4) < k - 12) else None
def statue(sc, x, y):
    """A hero in bronze on a stone block, a gold card held up."""
    m = 'copper'; sc.box(x - 6, y - 6, x + 6, y, TRIM, 3); sc.hline(x - 6, x + 6, y - 6, TRIM, 4); sc.vline(x + 5, y - 5, y, TRIM, 1)
    sc.fill(sc.poly([(x - 4.5, y - 7), (x - 3, y - 18), (x + 2.4, y - 18), (x + 4.6, y - 7)]), m, 2); sc.vline(x - 3, y - 17, y - 6, m, 4); sc.vline(x - 2, y - 17, y - 6, m, 3); sc.fill(sc.poly([(x + 1.6, y - 7), (x + 1.4, y - 18), (x + 2.6, y - 18), (x + 4.6, y - 7)]), m, 1)
    sc.box(x - 3, y - 25, x + 2, y - 19, m, 3); sc.box(x - 3, y - 25, x - 1, y - 20, m, 4); sc.vline(x + 1, y - 24, y - 19, m, 1); sc.hline(x - 3, x + 2, y - 25, m, 2)
    for a in (0, 1): sc.line(x + 2 + a, y - 16, x + 5 + a, y - 24, m, 3 - a)
    sc.box(x + 3, y - 33, x + 9, y - 25, 'gold', 4); sc.hline(x + 3, x + 9, y - 33, 'gold', 5); sc.vline(x + 8, y - 33, y - 25, 'gold', 2); sc.box(x + 5, y - 31, x + 7, y - 27, 'cloth_red', 2)
def tub(sc, x, y):
    """A clipped tree in a tub."""
    sc.box(x - 5, y - 7, x + 5, y, 'cloth_navy', 2); sc.vline(x - 5, y - 7, y, 'cloth_navy', 3); sc.hline(x - 5, x + 5, y - 7, 'gold', 4); sc.box(x - 1, y - 12, x + 1, y - 7, 'bark', 3)
    for cy, r_ in ((y - 16, 6.4), (y - 25, 4.6)): m = sc.ell(x - .5, cy, r_, r_ * .92); round_(sc, m, x, r_, 'leaf', 2, 5); sc.fill(m & (sc.yy > cy + r_ * .4), 'leaf', 2)
    sc.box(x - 3, y - 17, x - 1, y - 15, 'petal_white', 4); sc.box(x + 1, y - 20, x + 3, y - 18, 'petal_white', 3)

def scaffold(sc, x0, x1, y0, y1, seed=1, wall=None):
    """Poles, planks and a ladder over the part that comes next, the first courses of its wall behind them."""
    if wall:
        h = int((y1 - y0) * wall); top = y1 - h; m = ashlar(sc, x0, top, x1, y1, seed); r = random.Random(seed)
        for x in range(x0, x1, 12): d = r.choice([0, 0, 7]); sc.clear(sc.rect(x, top, x + 12, top + d) & m)
        sc.fill(m & ~np.roll(sc.m >= 0, 1, 0), WALL, 5)
    n = max(2, round((x1 - x0) / 17)); xs = [x0 + round((x1 - x0 - 2) * k / n) for k in range(n + 1)]; ys = list(range(y1 - 15, y0 - 2, -15))
    for i in range(n):
        if i % 2 == seed % 2 and ys: a, b = xs[i], xs[i + 1]; [sc.px(px_, py, 'wood', 2) for px_, py in AK.line_pts(a, ys[0], b, y1)]; [sc.px(px_, py, 'wood', 2) for px_, py in AK.line_pts(a, ys[-1], b, ys[-1] + 14)]
    for x in xs: sc.vline(x, y0 - 5, y1, 'wood_light', 3); sc.vline(x + 1, y0 - 5, y1, 'wood', 2)
    for y in ys: sc.box(x0 - 3, y, x1 + 3, y + 1, 'wood_light', 4); sc.box(x0 - 3, y + 1, x1 + 3, y + 3, 'wood', 3); sc.hline(x0 - 3, x1 + 3, y + 3, 'wood', 1)
    if len(ys) > 0:
        lx = xs[1] + 4
        for y in range(ys[0], y1): sc.px(lx, y, 'wood_light', 4); sc.px(lx + 5, y, 'wood', 2)
        for y in range(ys[0] + 2, y1, 3): sc.hline(lx + 1, lx + 5, y, 'wood_light', 3)
        sc.box(xs[-1] - 11, ys[0] - 6, xs[-1] - 3, ys[0], WALL, 4); sc.hline(xs[-1] - 11, xs[-1] - 3, ys[0] - 6, WALL, 5); sc.box(xs[0] + 5, ys[-1] - 5, xs[0] + 10, ys[-1], 'iron', 3); sc.vline(xs[0] + 5, ys[-1] - 5, ys[-1], 'iron', 5)
def crane(sc, x, foot, top, reach, load=40):
    """A mast, a long arm and a block of stone on its way up."""
    s = 1 if reach > 0 else -1
    sc.box(x - 2, top, x + 2, foot, 'wood', 3); sc.vline(x - 2, top, foot, 'wood', 5); sc.vline(x + 1, top, foot, 'wood', 1)
    for y in range(top + 8, foot, 9): sc.hline(x - 2, x + 2, y, 'wood_dark', 1)
    ax, ay = x + reach, top - 5
    for (px_, py) in AK.line_pts(x - s * 13, top + 5, ax, ay): sc.box(px_, py, px_ + 1, py + 3, 'wood', 3); sc.px(px_, py, 'wood', 5); sc.px(px_, py + 2, 'wood', 1)
    sc.box(x - s * 13 - 5, top + 4, x - s * 13 + 5, top + 13, 'stone', 3); sc.hline(x - s * 13 - 5, x - s * 13 + 5, top + 4, 'stone', 5); sc.box(x - 1, top - 9, x + 1, top, 'wood', 4)
    for q in (ax, x - s * 13): [sc.px(px_, py, 'straw', 2) for px_, py in AK.line_pts(x, top - 9, q, ay if q == ax else top + 4)]
    sc.vline(ax, ay + 3, ay + load, 'straw', 3); sc.box(ax - 6, ay + load + 3, ax + 7, ay + load + 12, WALL, 4); sc.hline(ax - 6, ax + 7, ay + load + 3, WALL, 5); sc.vline(ax + 6, ay + load + 4, ay + load + 12, WALL, 2); sc.line(ax - 5, ay + load + 3, ax, ay + load, 'straw', 3); sc.line(ax + 6, ay + load + 3, ax, ay + load, 'straw', 3)

def hall(k):
    sc = SC(W, H, seed=k + 1)
    if k == 0: lot(sc, 0); board(sc); return sc
    if k == 1: lot(sc, 1); board(sc, 92, 138); return sc
    if k in (2, 3, 4, 5): crane(sc, {2: 40, 3: 214, 4: 40, 5: 210}[k], G0, {2: 134, 3: 124, 4: 112, 5: 104}[k], {2: 62, 3: -58, 4: 66, 5: -66}[k], {2: 30, 3: 28, 4: 26, 5: 24}[k])
    if k in (6, 7, 8): crane(sc, {6: 124, 7: 66, 8: 124}[k], F1, {6: 84, 7: 78, 8: 74}[k], {6: -72, 7: 118, 8: 62}[k], {6: 34, 7: 34, 8: 26}[k])
    if k in (9, 10, 11): crane(sc, {9: 96, 10: 150, 11: 158}[k], F1 - 20, {9: 44, 10: 46, 11: 34}[k], {9: -58, 10: 50, 11: -36}[k], {9: 30, 10: 22, 11: 20}[k])
    if k >= 12: great(sc)
    base(sc, k >= 3); y9 = F1 - 3
    if k >= 10: tower(sc)
    if k >= 11: stars(sc)
    if k >= 9: 
        if k >= 11: sc_t = None
        roofs(sc, k >= 12)
    if k >= 7: floor2(sc, -1)
    if k >= 8: floor2(sc, 1)
    if k >= 4: wing1(sc, -1)
    if k >= 5: wing1(sc, 1)
    if k >= 6: floor2(sc, 0)
    if k >= 3: center1(sc, k >= 12)
    if k == 3 or k == 4 or k == 5: flat(sc, CEN[0] + 2, CEN[1] - 2, G1 - 6); rail(sc, CEN[0] - 2, CEN[1] + 2, G1 - 6, 8, 23)
    for need, (x0, x1) in ((4, WST), (5, EST)):
        if need <= k < need + 3: rail(sc, x0 - 1, x1 + 1, G1 - 4, 8, 22)
    # what comes next
    if k == 2: scaffold(sc, CEN[0], CEN[1], G1, G0 - 2, 3, .34); lumber(sc, 184, G0 - 2, 46, 3); blocks(sc, 14, G0 - 2, 4)
    elif k == 3: scaffold(sc, WST[0], WST[1] - 3, G1, G0 - 2, 5, .42); lumber(sc, 180, G0 - 2, 44, 3)
    elif k == 4: scaffold(sc, EST[0] + 3, EST[1], G1, G0 - 2, 7, .42)
    elif k == 5: scaffold(sc, CEN[0] + 3, CEN[1] - 3, F1, G1 - 6, 9, .4)
    elif k == 6: scaffold(sc, WST[0], WST[1] - 2, F1, G1 - 4, 11, .4)
    elif k == 7: scaffold(sc, EST[0] + 2, EST[1], F1, G1 - 4, 13, .4)
    elif k == 8:
        for x0, x1 in (WST, EST): rafters(sc, x0, x1, y9, y9 - 22)
        rafters(sc, CEN[0], CEN[1], y9, y9 - 30)
    elif k == 9: scaffold(sc, 18, 52, F1 - 62, F1 - 8, 15, .3)
    elif k == 10: scaffold(sc, 184, 228, F1 - 44, F1 - 8, 17, .4)
    elif k == 11: scaffold(sc, CX - 34, CX + 34, F1 - 74, F1 - 32, 19, .4)
    if 9 <= k: [banner2(sc, x, G1 + 9, 9, 30) for x in (30 - 0, 0)[:0]]
    if k >= 3: [lamp(sc, x, G0 - 6) for x in ((76, 172) if k < 12 else ())]
    if k >= 12:
        for x in (76, 173): statue(sc, x, G0 - 6)
        for x in (63, 185): lamp(sc, x, GY + 12)
        for x in (22, 48, 200, 226): tub(sc, x, GY + 11)
    return sc
def rafters(sc, x0, x1, y, top):
    """A roof before its slates: the bare frame."""
    n = max(4, (x1 - x0) // 9); ins = (y - top) // 2
    for i in range(n + 1): a = x0 + (x1 - x0 - 2) * i / n; b = x0 + ins + (x1 - x0 - 2 - ins * 2) * i / n; [(sc.px(px_, py, 'wood_light', 4), sc.px(px_ + 1, py, 'wood', 2)) for px_, py in AK.line_pts(a, y, b, top)]
    for f in (0, .5, 1): yy = y + (top - y) * f; sc.box(x0 + ins * f, yy - 1, x1 - ins * f, yy + 1, 'wood', 3); sc.hline(x0 + ins * f, x1 - ins * f, yy - 1, 'wood', 5)
def flags():
    """The two flags of the finished Hall, eight frames of a slow wave, 26x32 each; the pole's foot is at (3, 30)."""
    out = Image.new('RGBA', (26 * 8, 32))
    for f in range(8):
        sc = SC(26, 32, seed=1); sc.vline(2, 5, 31, 'iron', 4); sc.vline(3, 5, 31, 'iron', 2); sc.box(2, 3, 4, 5, 'gold', 5); ph = f / 8 * math.tau
        for k in range(19):
            w = k * .48 - ph; d = int(round(math.sin(w) * min(1.6, .3 + k * .09))); s = 3 + (math.sin(w + .8) > .45) - (math.sin(w + .8) < -.4)
            for a in range(10):
                if k > 13 and abs(a - 4.5) < (k - 13) * .9: continue
                sc.px(4 + k, 6 + a + d, 'cloth_red', s)
            if k in (7, 8, 9): sc.box(4 + k, 9 + d, 5 + k, 13 + d, 'gold', 4)      # the Hall's card on it
        img, _, _ = finish(sc); out.paste(img, (f * 26, 0))
    return out
def piles():
    """What has been brought for the next stage, laid down by the site as it comes in: four sizes of heap, 56x34 each."""
    out = Image.new('RGBA', (56 * 4, 34))
    for k in range(4):
        sc = SC(56, 34, seed=k)
        if k >= 1: lumber(sc, 2, 31, 30, 1 + (k >= 2) + (k >= 3))
        if k >= 2: blocks(sc, 33 if k < 3 else 30, 32, 1)
        if k >= 0: sc.fill(sc.poly([(20 + k * 4, 32), (22 + k * 4, 24), (27 + k * 4, 22), (32 + k * 4, 24), (34 + k * 4, 32)]), 'straw', 3); sc.box(24 + k * 4, 21, 30 + k * 4, 23, 'straw', 4); sc.vline(33 + k * 4, 26, 32, 'straw', 1); sc.vline(21 + k * 4, 25, 32, 'straw', 4)
        img, _, _ = finish(sc); out.paste(img.crop((0, 0, 56, 34)), (k * 56, 0))
    return out
if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'look':
        ks = [int(x) for x in a[1:]] or list(range(13)); alls = Image.new('RGBA', (W * 5, H * 3), (110, 150, 88, 255))
        for i, k in enumerate(ks):
            img, lit, _ = finish(hall(k)); alls.alpha_composite(img, ((i % 5) * W, (i // 5) * H))
            if a[1:]: bg = Image.new('RGBA', img.size, (110, 150, 88, 255)); bg.alpha_composite(img); bg.resize((img.width * 3, img.height * 3), 0).save('/tmp/hall_%d.png' % k); n = Image.new('RGBA', img.size, (34, 40, 66, 255)); d = np.asarray(img).astype(float) * [.42, .45, .62, 1]; n.alpha_composite(Image.fromarray(d.astype(np.uint8))); n.alpha_composite(lit.crop((0, 0) + img.size)); n.save('/tmp/hall_%d_n.png' % k)
        alls.save('/tmp/hall_all.png')
    else:
        for k in range(13): img, lit, _ = finish(hall(k)); img.save(R() + '/assets/world/grand_hall_%d.png' % k); lit.save(R() + '/assets/world/grand_hall_%d_lit.png' % k)
        piles().save(R() + '/assets/world/hall_piles.png'); flags().save(R() + '/assets/world/hall_flags.png')
