"""The dig, the full game: more to plant, and the small pictures that go with it.
    python3 art540_farm.py [look]
assets/dig/beds.png gets rows 5 to 12 (madder, saffron, silkweed, a young oak, wheat, pumpkins, glowcaps, barley) under the five it had; assets/dig/items.png the columns from 13 on:
acorns, wheat, madder, saffron and silkweed seeds, a blast keg, the adamant pick, pumpkin seeds, glowcap spores and barley seeds, and from 23 on those of the seven crops of the deeper layers. The order is DigBuild.ROWS and DB.DIG_ICONS."""
import json, math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import art500_dig as A
R, OUT = A.R, A.OUT
def T(c, a=255): return tuple(int(max(0, min(255, v))) for v in c[:3]) + (a,)

# ------------------------------------------------------------------ the plants
def silkweed():
    im = Image.new('RGBA', (30, 25)); q = im.load(); g = R('leaf'); w = R('ui_paper'); p = R('petal_blue')
    for k, (x0, h) in enumerate(((4, 18), (11, 22), (19, 20), (26, 17))):
        for y in range(h):
            x = x0 + int(round(math.sin(y * .18 + k) * .8)); q[x, 24 - y] = T(g[1 if y < 3 else 2])
            if y in (5, 9, 13) and y < h - 5:                          # leaves in pairs, narrow and pointed
                for s in (-1, 1):
                    for d in range(1, 5):
                        yy = 24 - y - d // 2; xx = x + s * d
                        if 0 <= xx < 30: q[xx, yy] = T(g[3 if d < 3 else 4] if s < 0 else g[2 if d < 3 else 3])
        cx, cy = x0 + int(round(math.sin((h - 1) * .18 + k) * .8)), 24 - h      # the pod, burst, with the silk coming out of it
        for dy in range(-3, 3):
            for dx in range(-3, 4):
                m = math.hypot(dx * .85, dy)
                if m <= 2.9 and 0 <= cx + dx < 30 and 0 <= cy + dy < 25: q[cx + dx, cy + dy] = T(np.array([246, 246, 252]) if m < 1.6 and dy < 1 else (np.array([214, 220, 238]) if dy < 1 else g[2]))
    return im
def oak():
    im = Image.new('RGBA', (30, 33)); q = im.load(); g = R('leaf'); b = R('bark'); ink = R('ink')
    for y in range(18, 33):
        for x in range(13, 17): q[x, y] = T(b[3 if x == 13 else (2 if x < 16 else 1)])
    for x, y in ((12, 32), (17, 32), (11, 32), (18, 32)): q[x, y] = T(b[1])
    blobs = ((15, 9, 9.5, 8.0), (8, 14, 6.8, 5.8), (22, 14, 6.8, 5.8), (15, 16, 8.5, 5.4))
    M = np.zeros((33, 30), bool); H = np.zeros((33, 30))
    for (cx, cy, rx, ry) in blobs:
        for y in range(33):
            for x in range(30):
                e = ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 + .10 * math.sin(x * 1.9 + y * 2.3)
                if e <= 1.0:
                    M[y, x] = True; nz = math.sqrt(max(0, 1 - e)); l = -((x + .5 - cx) / rx) * .45 - ((y + .5 - cy) / ry) * .75 + nz * .55; H[y, x] = max(H[y, x] - .12, l) if H[y, x] else l
    for y in range(33):
        for x in range(30):
            if not M[y, x]: continue
            edge = any(not (0 <= y + dy < 33 and 0 <= x + dx < 30) or not M[y + dy, x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            k = 1 if H[y, x] < .05 else (2 if H[y, x] < .42 else (3 if H[y, x] < .80 else 4))
            if (x * 5 + y * 3) % 7 == 0 and k > 1: k -= 1
            q[x, y] = T(g[0] * .8 if edge and H[y, x] < .5 else g[k])
    return im
def palm():
    """A young palm with coconuts on it."""
    im = A.prop('tree_palm0'); im = im.resize((27, 33), Image.LANCZOS); q = im.load(); lf, bk, b = R('leaf'), R('bark'), R('bark_dark')
    for y in range(im.height):                                        # back onto the colors it was painted in, with hard edges
        for x in range(im.width):
            r, g_, b_, a = q[x, y]
            if a < 120: q[x, y] = (0, 0, 0, 0); continue
            P = [tuple(int(v) for v in c) for rn in (lf, bk) for c in rn]; q[x, y] = min(P, key=lambda c: (c[0] - r) ** 2 + (c[1] - g_) ** 2 + (c[2] - b_) ** 2) + (255,)
    for x, y in ((10, 11), (15, 11), (13, 13)):
        for dx in range(3):
            for dy in range(3):
                if (dx, dy) != (2, 2): q[x + dx, y + dy] = T(bk[3] if (dx, dy) == (0, 0) else bk[1 if dx + dy > 2 else 2])
    return im
def beds():
    old = Image.open(OUT + 'beds.png').convert('RGBA').crop((0, 0, 160, 200)); im = Image.new('RGBA', (160, 800)); im.alpha_composite(old); box = A.bed_box(); g = R('leaf')
    def stand(cell, spr, x, y): cell.alpha_composite(spr, (int(x - spr.width // 2), int(y - spr.height)))
    rows = [A.prop('pig_madder'), A.prop('pig_saffron'), silkweed(), oak(), A.prop('crop_wheat'), A.prop('pumpkin'), A.prop('glowshrooms'), A.prop('crop_barley'), palm(), A.prop('lily'), A.prop('cactus'), A.prop('crop_chili'), A.prop('crop_yam'), A.prop('crop_starfruit'), A.prop('bush_frost')]
    for j, full in enumerate(rows):
        for i in range(4):
            c = box.copy(); q = c.load()
            if i == 0:
                for x in range(9, 33, 5): q[x, 29] = T(R('ui_paper')[1]); q[x + 1, 30] = T(R('soil')[0])
            elif i == 1:
                for k, x in enumerate(range(9, 33, 5 if j != 3 else 11)):
                    y = 29 + k % 2
                    for dx, dy, cc in ((0, 0, 1), (0, -1, 2), (-1, -2, 3), (1, -2, 4), (0, -2, 2)): q[x + dx, y + dy] = T(g[cc])
            else:
                s = full if i == 3 else full.resize((max(1, int(full.width * .62)), max(1, int(full.height * .62))), Image.NEAREST)
                if i == 2:
                    z = s.load()
                    for y in range(s.height):
                        for x in range(s.width):
                            r_, g_, b_, a_ = z[x, y]
                            if a_ and not (g_ > r_ * 1.05 and g_ > b_ * 1.05) and j not in (3, 8): v = int(min(4, max(1, (r_ + g_ + b_) / 150.))); z[x, y] = T(g[v], a_)
                if s.width < 24 and j not in (3, 8): stand(c, s, 13, 32); stand(c, s, 27, 33)
                else: stand(c, s, 20, 33)
            im.paste(c, (i * 40, (5 + j) * 40))
    return im

# ------------------------------------------------------------------ the small pictures
# an acorn and an ear of wheat, small and large
MAPS = {'acorn': ((['..c..', '.ccC.', 'cccCC', 'nnnmm', '.nnm.', '..m..'], ['...cc...', '.ccccCC.', 'cccccCCC', 'cCcCcCcC', '.nnnnmm.', '.Nnnnmm.', '..nnmm..', '...mm...']), {'c': ('bark', 2), 'C': ('bark', 1), 'n': ('wood', 4), 'N': ('wood_light', 4), 'm': ('wood', 2)}),
        'straw': ((['..g..', '.g.g.', 'g.g.h', '.g.h.', 'g.g.h', '.gsh.', '..s..'], ['...g...', '..g.h..', '.g.s.h.', 'gg.s.hh', '.g.s.h.', 'gg.s.hh', '.g.s.h.', '..gsh..', '...s...', '...s...']), {'g': ('gold', 3), 'h': ('gold', 2), 's': ('straw', 1)})}
def items():
    old = Image.open(OUT + 'items.png').convert('RGBA').crop((0, 0, 24 * 13, 40)); im = Image.new('RGBA', (24 * 30, 40)); im.alpha_composite(old); px = im.load(); pp, bg, ink, lf = R('ui_paper'), R('cloth_brown'), R('ink'), R('leaf')
    def P(x, y, c): px[int(x), int(y)] = T(c)
    for i, rn in ((0, 'acorn'), (1, 'straw'), (2, 'cloth_red'), (3, 'magic_gold'), (4, 'cloud'), (7, 'hair_ginger'), (8, 'magic_teal'), (9, 'reed'), (10, 'bark_pale'), (11, 'cloth_pink'), (12, 'crystal_pink'), (13, 'petal_red'), (14, 'cloth_purple'), (15, 'petal_yellow'), (16, 'cloth_blue')):      # paper bags of seeds, as the first four: what they grow into is on the bag
        for (oy, n) in ((0, 16), (16, 24)):
            w, h = (11, 13) if n == 16 else (16, 19); ox = (13 + i) * 24 + (n - w) // 2; top = oy + n - h - 1
            for y in range(h):
                for x in range(w):
                    edge = x in (0, w - 1) or y in (0, h - 1); q = ink[0] if edge else (pp[1] if x < w - 3 else pp[0]) * (1.0 if y > 3 else .82)
                    if not edge and y == 3: q = bg[2]
                    dx, dy = x - (w - 1) / 2., y - h * .58; m = math.hypot(dx, dy); r0 = n * .19
                    if rn in MAPS:
                        mp, col = MAPS[rn]; mp = mp[0 if n == 16 else 1]; ix, iy = x - (w - len(mp[0])) // 2, y - int(round(h * .58 - len(mp) / 2.))
                        if 0 <= iy < len(mp) and 0 <= ix < len(mp[0]) and mp[iy][ix] != '.': q = R(col[mp[iy][ix]][0])[col[mp[iy][ix]][1]]
                    elif rn == 'cloud':
                        if m <= r0: q = (250, 250, 255) if dy < 0 else (212, 218, 238)
                    else:
                        r = R(rn)
                        if m <= r0: q = r[3] if m < r0 * .6 else r[1]
                    if n == 24 and x in (w // 2 - 4, w // 2 + 3) and y in (h - 6, h - 5) and not edge: q = lf[2]
                    P(ox + x, top + y, q)
    for (oy, n) in ((0, 16), (16, 24)):                              # 18: a blast keg: a small barrel with a fuse, and a spark on it
        w, h = (10, 11) if n == 16 else (15, 17); ox = 18 * 24 + (n - w) // 2; top = oy + n - h - 1; b = R('wood'); s = R('iron'); f = R('ember'); rd = R('cloth_red')
        for y in range(h):
            bulge = 1 if 2 <= y < h - 2 else 0
            for x in range(w):
                if (x == 0 or x == w - 1) and not bulge: continue
                e = x in (0, w - 1) or y in (0, h - 1) or (not bulge and x in (1, w - 2)); u = x / float(w - 1); q = ink[0] if e else b[4 if u < .3 else (3 if u < .55 else (2 if u < .8 else 1))]
                if not e and y in ((2, h - 3) if n == 16 else (3, 4, h - 5, h - 4)): q = s[3 if u < .4 else 1]
                if not e and abs(y - h / 2.) < (1.2 if n == 16 else 2.2): q = rd[3 if u < .45 else 2]
                P(ox + x, top + y, q)
        for k in range(3 if n == 16 else 5): P(ox + w // 2 + (k + 1) // 2, top - 1 - k, R('straw')[2])
        x, y = ox + w // 2 + (2 if n == 16 else 3), top - (4 if n == 16 else 6)
        for dx, dy, c in ((0, 0, 4), (1, 0, 3), (-1, 0, 3), (0, 1, 3), (0, -1, 3)): P(x + dx, max(oy, y + dy), f[min(c, len(f) - 1)])
    r = np.array([(14, 44, 30), (30, 78, 50), (46, 104, 68), (78, 152, 102), (140, 232, 168)], float); w = R('wood')      # 19: the pick, in adamant: green, as its bars are
    for (oy, n) in ((0, 16), (16, 24)):
        for y, row in enumerate(A.PICK if n == 16 else A.PICK24):
            for x, c in enumerate(row):
                q = {'#': ink[0], 'M': r[-1], 'm': r[len(r) // 2 + 1], 'd': r[1], 'h': w[4], 'H': w[2]}.get(c)
                if q is not None: P(19 * 24 + x, oy + y, q)
    return im
if __name__ == '__main__':
    b = beds(); b.save(OUT + 'beds.png'); q = items(); q.save(OUT + 'items.png')
    if 'look' in sys.argv:
        L = Image.new('RGBA', (1460, 1000), (96, 70, 52, 255)); L.alpha_composite(b.crop((0, 0, 160, 200)).resize((640, 800), Image.NEAREST), (4, 4)); L.alpha_composite(b.crop((0, 320, 160, 520)).resize((640, 800), Image.NEAREST), (660, 4)); z = q.crop((24 * 15, 0, 24 * 23, 40)); L.alpha_composite(z.resize((z.width * 5, z.height * 5), Image.NEAREST).crop((0, 0, 960, 190)), (4, 808)); L.convert('RGB').save('/tmp/farm.png')
