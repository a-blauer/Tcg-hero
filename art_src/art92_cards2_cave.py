# 0.92.0 (cards2): the caves' card pictures (CARD_ART_BRIEFS.md section F, 97-102): the six creatures that live under every region
# (their world sheets are the region 4 creature helper's, art92_cr4_under.py, read only here for their form colours). Each species:
# pic(form_index, f) -> the tall picture (134 x 224) of that form and its focus point, drawn in its brief's pose, camera and light.
# Underground the light is never even: near-black cool rock, lit only in pools by the named source (crystal, lamp, torch, a shaft of
# daylight, the creature's own gem); the Dusk form turns those lights lower and cooler, the Gilded form warms them to gold.
import math
import numpy as np
from art92_cards2_zones import *          # noqa: F401,F403
import art92_cr4_under as UNDER

LIGHT = {   # the colour a cave light paints its pool in, by the form's hour
    'crystal': {'cave': 'light_cool', 'cave_low': 'magic_violet', 'cave_gold': 'light_warm'},
    'lamp': {'cave': 'light_warm', 'cave_low': 'cloth_orange', 'cave_gold': 'light_warm'},
    'gem': {'cave': 'magic_blue', 'cave_low': 'magic_violet', 'cave_gold': 'magic_gold'},
}


def rock_of(t):
    """The cave's rock (ramp, first step) by hour: Pale a step brighter, Dusk a step darker."""
    return ('basalt', 2 if t.get('pale') else (1 if t['name'] != 'cave_low' else 1))


def cave_backdrop(s, t, seed=3, k=0.0):
    rr, rf = rock_of(t)
    rock_wall(s, t, ramp=rr, first=rf, seed=seed, k=k + (0.08 if t.get('pale') else 0.0) + (-0.06 if t['name'] == 'cave_low' else 0.0))


def light_pool(s, x, y, rx, ry, t, kind='crystal', k=2):
    """A pool of light on the rock round a source: rings one and two steps lighter (the source itself is drawn bright in its sprite)."""
    glow_pool(s, x, y, rx, ry, None, k=k)


def cave_floor(s, t, y_at, seed=4):
    """The cave floor from a wavy edge down: flat rock a step lighter than the walls, a few loose stones."""
    rr, rf = rock_of(t)
    band_wave(s, y_at, 210, C(rr, rf + 1))
    band_wave(s, lambda x: y_at(x) + 3, lambda x: y_at(x) + 5 + math.sin(x * 0.3), C(rr, rf + 2))
    for x in [(seed * 37 + i * 23) % 134 for i in range(6)]:
        yy = y_at(x) + 8 + (x * 7) % 12
        c = PC(key=t['key']); m = c.mat(rr, 2, rf + 1); c.form(c.ellipse(x, yy, 3 + (x % 3), 2), m, sigma=0.8); s.over(single(c, 1))


# =========================================================================== 97. Cave Bat: banking through the cave, shrieking
def bat_creature(f, t, key, cx=56.0, cy=46.0):
    """The bat banking toward us and to the right, 3/4 front: a small furry body, a paler chest, a short snub snout with a nose-leaf,
    two very large pointed ears pale inside, two small red eyes, the mouth open with two fangs (the shriek); two wings, each an arm to
    the wrist (a small thumb claw there) and three long finger bones with dark scalloped membrane between them and back to the body;
    the near wing up and wide, the far wing lower and foreshortened; two small feet tucked up."""
    dl = t['dl']; amb = t['amb'] + 0.04; layers = []
    bd = (f['body'], 3, max(1, min(len(PAL.ramp(f['body'])) - 3, f.get('first', 1))))
    wg = (f['wing'], 3, max(1, min(len(PAL.ramp(f['wing'])) - 3, f.get('wing_first', 1))))
    def wing(c, wm, am, sh, el, wr, tips, root_back, dk):
        mem = c.poly([sh, el, wr] + [tips[0]] + [((tips[i][0] + tips[i + 1][0]) / 2 + (root_back[0] - wr[0]) * 0.12, (tips[i][1] + tips[i + 1][1]) / 2 + (root_back[1] - wr[1]) * 0.12) if False else tips[i + 1] for i in range(len(tips) - 1)] + [root_back])
        c.form(mem, wm, amb=amb, dl=dl + dk, sigma=3.0)
        for i in range(len(tips) - 1):                                         # the scallops: the trailing edge bows in between finger tips
            a, b = tips[i], tips[i + 1]
            notch = c.ellipse((a[0] + b[0]) / 2 + (wr[0] - (a[0] + b[0]) / 2) * 0.0, (a[1] + b[1]) / 2, math.hypot(b[0] - a[0], b[1] - a[1]) * 0.42, 3.2)
            c.clear(notch & mem & ~c.limbm([wr, a], [2.4, 1.4]) & ~c.limbm([wr, b], [2.4, 1.4]))
        c.form(c.limbm([sh, el, wr], [4.0, 3.2, 2.8]), am, amb=amb, dl=dl + dk + 0.04, sigma=1.0)
        for tp in tips: c.form(c.limbm([wr, tp], [2.2, 1.2]), am, amb=amb, dl=dl + dk + 0.04, sigma=0.6)
        c.form(c.poly([(wr[0] - 1, wr[1]), (wr[0] + 1.5, wr[1] - 4), (wr[0] + 2, wr[1] + 0.5)]), am, sigma=0.6, dl=dl + dk)   # the thumb claw
    # -- the far wing (lower right, foreshortened), behind the body
    c = PC(key=key); wm = c.mat(*wg); am = c.mat(*bd)
    wing(c, wm, am, (cx + 6, cy - 2), (cx + 18, cy + 2), (cx + 28, cy + 6), [(cx + 46, cy + 4), (cx + 44, cy + 16), (cx + 34, cy + 24)], (cx + 6, cy + 8), -0.14)
    layers.append(layer(c))
    # -- the body, the feet tucked up
    c = PC(key=key); bm = c.mat(*bd)
    body = c.ellipse(cx, cy, 10, 11)
    c.form(body, bm, amb=amb, dl=dl, sigma=3.0)
    c.add(c.ellipse(cx + 2, cy + 3, 6, 7) & body, 0.12)                       # the paler chest
    for dx in (-3, 3): c.form(c.limbm([(cx + dx, cy + 9), (cx + dx + 1, cy + 14)], [2.4, 1.8]), bm, amb=amb, dl=dl - 0.06, sigma=0.6)
    layers.append(layer(c))
    # -- the near wing (up and wide to the left), over the body's shoulder
    c = PC(key=key); wm = c.mat(*wg); am = c.mat(*bd)
    wing(c, wm, am, (cx - 6, cy - 4), (cx - 20, cy - 16), (cx - 30, cy - 24), [(cx - 54, cy - 30), (cx - 52, cy - 12), (cx - 44, cy + 2)], (cx - 8, cy + 6), 0.0)
    layers.append(layer(c))
    # -- the head: huge ears, a snub snout with a nose-leaf, the mouth open
    c = PC(key=key); bm = c.mat(*bd); im = c.mat(f['inner'], 2, max(1, f.get('inner_first', 1))); mo = c.mat('berry', 2, 1)
    hx, hy = cx + 4, cy - 12
    for (ex, tip, s_) in (((hx - 5, hy - 2), (hx - 12, hy - 22), -1), ((hx + 5, hy - 2), (hx + 10, hy - 21), 1)):
        ear = c.poly([(ex[0] - 4, ex[1] + 1), tip, (ex[0] + 4, ex[1] + 1)])
        c.form(ear, bm, amb=amb, dl=dl + (0.02 if s_ < 0 else -0.06), sigma=1.4)
        inner = c.poly([(ex[0] - 2, ex[1] - 1), (tip[0] + (ex[0] - tip[0]) * 0.18, tip[1] + 4), (ex[0] + 2, ex[1] - 1)])
        c.paint(inner & ear, im, 0.5)
    head = c.ellipse(hx, hy, 8.5, 7.5)
    c.form(head, bm, amb=amb, dl=dl + 0.04, sigma=2.4)
    c.form(c.ellipse(hx + 3, hy + 2, 4.2, 3.4), bm, amb=amb, dl=dl + 0.14, sigma=1.0)          # the snub snout
    c.form(c.poly([(hx + 2, hy), (hx + 3.5, hy - 4), (hx + 5, hy)]), bm, sigma=0.6, dl=dl + 0.1)   # the nose-leaf
    c.paint(c.ellipse(hx + 2.5, hy + 6, 3.4, 2.4), mo, 0.35)                                    # the open mouth
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        c.form(c.poly([(hx - 2, hy - 6), (hx - 1, hy - 13), (hx + 1, hy - 6)]), hn, sigma=0.7, dl=0.1)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.2, dy=1.0, col='light_cool' if t['name'] == 'cave' else None, up=1, width=1))
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(hx - 3, hy - 2), (hx - 2, hy - 2), (hx + 3, hy - 2), (hx + 4, hy - 2)], ec)
    fc = C('salt', 3)
    d.dots([(hx + 1, hy + 5), (hx + 1, hy + 6), (hx + 4, hy + 5), (hx + 4, hy + 6)], fc)                 # two fangs
    return face_layer(img, d), (hx, hy), (hx + 4, hy + 6)


def cave_bat(fi, f, base='cave'):
    kind = form_kind(f['name']); t = TT(base, kind)
    key = (0.2, 0.8, 0.6)                                                       # cool light from the crystals below
    s = Scene(t)
    cave_backdrop(s, t, seed=5)
    # the distant exit: a pale glow far back at the upper right
    gc = C(*lift(t, ('light_cool', 1) if t['name'] != 'cave_gold' else ('light_warm', 1)))
    s.fill(ellipse_mask(W, H, 112, 8 + OY, 12, 9), C('basalt', 3)); s.fill(ellipse_mask(W, H, 112, 8 + OY, 7, 5), gc)
    rr, rf = rock_of(t)
    stalactites(s, t, [(8, -22, 40, 10), (26, -22, 30, 7), (60, -22, 22, 6), (88, -22, 34, 9), (126, -22, 44, 11), (100, -22, 20, 5)], ramp=rr, first=rf)
    cave_floor(s, t, lambda x: 96 + 2 * math.sin(x * 0.07))
    crystal_cluster(s, 22, 98, 16, t, ramp='crystal_blue', first=1, n=4, seed=3)
    crystal_cluster(s, 112, 100, 14, t, ramp='crystal_blue', first=1, n=3, seed=4)
    light_pool(s, 22, 88, 30, 18, t, 'crystal'); light_pool(s, 112, 90, 26, 14, t, 'crystal')
    bat, foc, mouth = bat_creature(f, t, key)
    s.over(bat)
    # the shriek: three thin arcs leaving the mouth, faint violet
    a = np.array(s.img()); sc_ = C(*lift(t, ('magic_violet', 3)))
    for r in (7, 12, 17):
        for ang in np.linspace(-0.7, 0.7, int(r * 2.4)):
            x = mouth[0] + 3 + math.cos(ang) * r; y = mouth[1] + math.sin(ang) * r * 0.9
            xi, yi = int(x), int(y + OY)
            if 0 <= xi < W and 0 <= yi < H and not mask_of(bat)[yi, xi]: a[yi, xi, :3] = sc_
    calm = Scene(t); calm.set(Image.fromarray(a, 'RGBA')); calm_bottom(calm, 116, 2); dark_edges(calm, 1, 6)
    return finish(calm.img(), kind, 113, avoid=lambda p: 0 < p[0] < 110 and 0 < p[1] < 80), foc


# =========================================================================== 98. Ore Crawler: chewing into the rock
def crawler_creature(f, t, key):
    """The giant cave woodlouse facing left into a rock wall, 3/4: a long low arched body under SEVEN overlapping plates (pale lower
    rims, dark seams), a small head plate with two short jointed feelers, two small dark eyes and two mandibles biting the rock, seven
    pairs of short legs (the near row seen whole, the far row's feet between them), a rounded tail plate with two short prongs, angular
    lumps of bright ore grown up through its middle plates."""
    dl = t['dl']; amb = t['amb']; layers = []
    bd = (f['body'], 3, max(1, min(len(PAL.ramp(f['body'])) - 3, f.get('first', 1))))
    hd = (f.get('head', f['body']), 3, max(1, min(len(PAL.ramp(f.get('head', f['body']))) - 3, f.get('head_first', 1))))
    lg = C(f['leg'], max(1, f.get('leg_first', 1))); lg2 = C(f['leg'], max(1, f.get('leg_first', 1)) + 1)
    xs = [112 - i * 11.5 for i in range(7)]                                   # plate centres, tail (right) to head (left)
    ys = [70 - 14 * math.sin(math.pi * (i + 0.5) / 7.0) for i in range(7)]
    # -- legs: the far row first (darker feet between), then the near row
    c = PC(key=key)
    for i in range(7):
        x = xs[i]
        for px, py in line_pts(x + 2, 74 + OY, x + 4, 86 + OY): c.thin[(px, py)] = lg
        for px, py in line_pts(x - 3, 76 + OY, x - 4, 82 + OY):
            for dx in (0, 1): c.thin[(px + dx, py)] = lg2
        for px, py in line_pts(x - 4, 82 + OY, x - 2, 88 + OY):
            for dx in (0, 1): c.thin[(px + dx, py)] = lg2
    for px, py in line_pts(xs[0] + 6, 74 + OY, xs[0] + 14, 72 + OY): c.thin[(px, py)] = lg2        # the tail prongs
    for px, py in line_pts(xs[0] + 6, 77 + OY, xs[0] + 13, 78 + OY): c.thin[(px, py)] = lg2
    layers.append(layer(c))
    # -- the plates, back (tail) to front, each overlapping the one behind it
    for i in range(7):
        c = PC(key=key); bm = c.mat(*bd)
        ry = 17 - abs(i - 3) * 1.6
        plate = c.ellipse(xs[i], ys[i] + 6, 8.6, ry) & c.rect(0, -30, 134, 78)
        c.form(plate, bm, amb=amb, dl=dl - 0.02 * abs(i - 3), sigma=3.0)
        c.add(plate & c.rect(0, 73, 134, 78), 0.18)                            # the pale lower rim
        layers.append(layer(c))
    # -- ore grown up through the middle plates
    c = PC(key=key); om = c.mat(f['ore'], 3, max(1, min(len(PAL.ramp(f['ore'])) - 3, f.get('ore_first', 1))))
    for (i, h, lean) in ((2, 12, -0.3), (3, 15, 0.1), (4, 11, 0.35), (3, 8, -0.7)):
        bx, by = xs[i] + lean * 6, ys[i] - 8
        tip = (bx + lean * h, by - h); w_ = h * 0.38
        c.plane(c.poly([(bx - w_, by + 3), tip, (bx, by + 3)]), om, (-0.6, -0.6, 0.5), amb=0.3)
        c.plane(c.poly([(bx, by + 3), tip, (bx + w_, by + 3)]), om, (0.6, -0.2, 0.7), amb=0.3)
    layers.append(layer(c))
    # -- the head plate, low at the front, the mandibles in the rock
    c = PC(key=key); hm = c.mat(*hd); jm = c.mat(f['jaw'], 2, max(1, f.get('jaw_s', 1)))
    hx, hy = xs[6] - 10, 70
    c.form(c.ellipse(hx, hy, 9, 8), hm, amb=amb, dl=dl + 0.04, sigma=2.4)
    for sgn in (-1, 1):
        c.form(c.poly([(hx - 6, hy + 2 + sgn * 2), (hx - 14, hy + 2 + sgn * 5), (hx - 13, hy + 2 + sgn * 1)]), jm, sigma=0.7, dl=dl + 0.1)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        c.form(c.poly([(hx - 2, hy - 7), (hx - 4, hy - 15), (hx + 1, hy - 7)]), hn, sigma=0.7, dl=0.1)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=-0.7, dy=-0.7, col='light_warm' if t['name'] != 'cave_low' else None, up=1, width=1))
    d = PC(key=key); ec = C(*f['eye']) if f['eye'][0] != 'ink' else C('ink', 0)
    d.dots([(hx - 4, hy - 3), (hx - 3, hy - 3), (hx - 4, hy - 2), (hx - 3, hy - 2)], ec); d.dot(hx - 3, hy - 3, C('salt', 3))
    fc = C(f['leg'], max(1, f.get('leg_first', 1)) + 1)
    d.line([(hx - 6, hy - 5), (hx - 12, hy - 12), (hx - 18, hy - 14)], fc); d.line([(hx - 4, hy - 6), (hx - 7, hy - 15), (hx - 12, hy - 20)], fc)
    return face_layer(img, d), (hx - 4, hy - 2), (hx - 14, hy + 2)


def ore_crawler(fi, f, base='cave'):
    kind = form_kind(f['name']); t = TT(base, kind)
    key = (-0.7, -0.6, 0.5)                                                     # the lantern up on the left
    s = Scene(t)
    cave_backdrop(s, t, seed=7)
    rr, rf = rock_of(t)
    # the mine tunnel: two timber props and a beam, the lantern hanging from it
    c = PC(key=key); wm = c.mat('wood_dark', 3, 1)
    for x in (52, 120):
        c.cylinder(c.rect(x - 4, 6, x + 4, 92), wm, x - 4, x + 4, amb=0.3)
    c.form(c.rect(40, 2, 134, 10), wm, sigma=1.4)
    s.over(single(c, 3))
    lx, ly = 62, 20
    lc = PC(key=key); lm = lc.mat('iron', 2, 1)
    lc.form(lc.rect(lx - 3, ly, lx + 3, ly + 8), lm, sigma=0.7); s.over(single(lc, 1))
    for yy in range(10, ly): put(s, lx, yy, C('iron', 1))
    s.fill(PC().rect(lx - 2, ly + 2, lx + 2, ly + 7), C('light_warm', 2) if t['name'] != 'cave_low' else C('cloth_orange', 3))
    light_pool(s, lx, ly + 18, 60, 44, t, 'lamp')
    # the rock wall it chews into, on the left
    c = PC(key=key, seed=9); m = c.mat(rr, 3, rf + 1)
    wall = c.poly([(-2, -22), (30, -22), (34, 40), (28, 62), (34, 96), (-2, 96)])
    c.plane(wall, m, (0.6, -0.4, 0.7), amb=0.25)
    c.plane(wall & c.poly([(-2, 30), (34, 40), (28, 62), (-2, 70)]), m, (0.8, 0.0, 0.6), amb=0.25)
    s.over(single(c, 4))
    cave_floor(s, t, lambda x: 88 + 1.5 * math.sin(x * 0.08), seed=6)
    s.set(shadow_on(s.img(), 76, 89, 44, 2.6, k=1))
    cr, foc, bite = crawler_creature(f, t, key)
    s.over(cr)
    # crumbs falling from the bite
    crumbs = [(bite[0] - 4, bite[1] + 4), (bite[0] - 1, bite[1] + 9), (bite[0] - 6, bite[1] + 13), (bite[0] - 2, bite[1] + 16), (bite[0] - 8, bite[1] + 7)]
    img = motes(s.img(), crumbs, [C(rr, rf + 2), C(rr, rf + 3)], 'big')
    calm = Scene(t); calm.set(img); calm_bottom(calm, 116, 2); dark_edges(calm, 1, 6)
    return finish(calm.img(), kind, 127, avoid=lambda p: 20 < p[0] < 124 and 20 < p[1] < 94), foc


# =========================================================================== 99. Pale Newt: swimming toward us under the pool's surface
def newt_creature(f, t, key):
    """The olm swimming toward us just under the surface, 3/4 front: a long thin waxy body in an S from its tail far back at the upper
    left (thin, small with distance) to its head near us at the lower right, turned to face us; a flat blunt spade of a head seen from
    the front and a little above, with NO eyes (smooth skin where they would be) and a wide plain mouth line along its front edge;
    three feathery gills on each side of the back of the head, fanned out; four tiny thin legs set far apart (two just behind the head,
    two near the tail), paddling; a flattened tail with a low fin."""
    dl = t['dl']; amb = t['amb'] + 0.1; layers = []
    bd = (f['body'], 3, max(1, min(len(PAL.ramp(f['body'])) - 3, f.get('first', 1))))
    gl = (f['gill'], 3, max(1, min(len(PAL.ramp(f['gill'])) - 3, f.get('gill_first', 1))))
    q = PC().curve([(10, 40), (26, 37), (40, 43), (45, 54), (56, 62), (72, 61), (84, 64), (90, 70)], 10)
    n = len(q); radii = [1.4 + 5.2 * (i / (n - 1.0)) ** 1.15 for i in range(n)]
    hx, hy = 92.0, 76.0
    # -- the far legs (the right-hand ones, behind the body) and the far gills
    c = PC(key=key); lm = c.mat(*bd); gm = c.mat(*gl)
    for (root, knee, foot) in (((hx + 8, hy + 1), (hx + 15, hy + 3), (hx + 17, hy + 7)), ((q[int(n * 0.36)][0] + 2, q[int(n * 0.36)][1] - 2), (q[int(n * 0.36)][0] + 6, q[int(n * 0.36)][1] - 7), (q[int(n * 0.36)][0] + 9, q[int(n * 0.36)][1] - 7))):
        c.form(c.limbm([root, knee, foot], [2.6, 2.0, 1.8]), lm, amb=amb, sigma=0.6, dl=dl - 0.06)
    for ang in (-75, -45, -15):                                                  # the right-hand gills, fanned up and out
        a_ = math.radians(ang); root = (hx + 6, hy - 4); tip = (root[0] + math.cos(a_) * 11, root[1] + math.sin(a_) * 10)
        c.form(c.limbm([root, tip], [3.0, 1.8]), gm, sigma=0.8, dl=dl - 0.06)
        for k_ in range(1, 4):
            px, py = root[0] + (tip[0] - root[0]) * k_ / 4.0, root[1] + (tip[1] - root[1]) * k_ / 4.0; nx, ny = -math.sin(a_), math.cos(a_)
            c.form(c.limbm([(px, py), (px + nx * 2.6, py + ny * 2.6)], [1.4, 1.0]) | c.limbm([(px, py), (px - nx * 2.6, py - ny * 2.6)], [1.4, 1.0]), gm, sigma=0.5, dl=dl)
    layers.append(layer(c))
    # -- the body: one continuous S, thickest behind the head, the tail with its low fin
    c = PC(key=key); bm = c.mat(*bd); fm = c.mat(f['fin'], 2, max(1, f.get('fin_first', 1))); bl = c.mat(f['belly'], 2, max(1, f.get('belly_first', 1)))
    nf = int(n * 0.42); fin = c.limbm(q[:nf], [radii[i] * 2 + 3.4 * math.sin(math.pi * min(1.0, (i + 1.0) / nf)) ** 0.7 for i in range(nf)])   # the low tail fin, widest mid-tail, to a point
    c.form(fin, fm, amb=amb, dl=dl, sigma=1.0)
    body = c.blank()
    for (x, y), r in zip(q, radii): body |= c.ellipse(x, y, r, r)
    L = c.shade(body, amb=amb, sigma=2.4); c.paint(body, bm, L, dl)
    belly = c.blank()
    for (x, y), r in zip(q, radii): belly |= c.ellipse(x + r * 0.15, y + r * 0.6, r * 0.62, r * 0.36)
    c.paint(belly & body, bl, L, dl + 0.04)
    if f.get('saddle'):
        sd = c.mat(f['saddle'], 2, max(1, f.get('saddle_first', 1)))
        for i in range(int(n * 0.3), int(n * 0.85), 7):
            x, y = q[i]; c.paint(c.ellipse(x, y - radii[i] * 0.35, radii[i] * 0.7, radii[i] * 0.42) & body, sd, 0.45)
    if f.get('fins'):
        fs = c.mat(f['fins'], 3, None)
        for i in range(int(n * 0.35), int(n * 0.85), 7):
            x, y = q[i]; c.form(c.poly([(x - 2.2, y - radii[i] + 1), (x + 0.5, y - radii[i] - 5), (x + 2.4, y - radii[i] + 1)]), fs, sigma=0.7, dl=0.12)
    layers.append(layer(c))
    # -- the near legs (the left-hand ones), paddling out to the side
    c = PC(key=key); lm = c.mat(*bd)
    for (root, knee, foot) in (((hx - 8, hy + 1), (hx - 15, hy + 3), (hx - 17, hy + 7)), ((q[int(n * 0.4)][0] - 2, q[int(n * 0.4)][1] + 2), (q[int(n * 0.4)][0] - 7, q[int(n * 0.4)][1] + 6), (q[int(n * 0.4)][0] - 9, q[int(n * 0.4)][1] + 9))):
        c.form(c.limbm([root, knee, foot], [2.8, 2.2, 2.0]), lm, amb=amb, sigma=0.6, dl=dl)
    layers.append(layer(c))
    # -- the head, turned to face us: a flat blunt spade, broad at the front; the left-hand gills fanned up and out
    c = PC(key=key); bm = c.mat(*bd); gm = c.mat(*gl)
    for ang in (-105, -135, -165):
        a_ = math.radians(ang); root = (hx - 6, hy - 4); tip = (root[0] + math.cos(a_) * 12, root[1] + math.sin(a_) * 10)
        c.form(c.limbm([root, tip], [3.2, 2.0]), gm, sigma=0.8, dl=dl + 0.04)
        for k_ in range(1, 4):
            px, py = root[0] + (tip[0] - root[0]) * k_ / 4.0, root[1] + (tip[1] - root[1]) * k_ / 4.0; nx, ny = -math.sin(a_), math.cos(a_)
            c.form(c.limbm([(px, py), (px + nx * 2.8, py + ny * 2.8)], [1.6, 1.0]) | c.limbm([(px, py), (px - nx * 2.8, py - ny * 2.8)], [1.6, 1.0]), gm, sigma=0.5, dl=dl + 0.1)
    head = c.poly([(hx - 8, hy - 6), (hx - 3, hy - 9), (hx + 4, hy - 9), (hx + 9, hy - 6), (hx + 11, hy), (hx + 9, hy + 5), (hx + 3, hy + 7), (hx - 4, hy + 7), (hx - 10, hy + 4), (hx - 10, hy - 1)])
    c.form(head, bm, amb=amb, dl=dl + 0.06, sigma=2.4)
    c.add(head & c.ellipse(hx, hy + 6, 9, 2.4), -0.08)                           # the chin, turned down a little away from the light
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None)
        c.form(c.poly([(hx - 1, hy - 8), (hx + 1, hy - 15), (hx + 3, hy - 8)]), hn, sigma=0.7, dl=0.1)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.0, dy=-1.0, col=None, up=1, width=1))
    d = PC(key=key); mc = PAL.darker(C(bd[0], bd[2]), 2)
    d.dots([(hx - 5, hy + 3), (hx - 4, hy + 4)] + [(x, hy + 4) for x in range(int(hx - 3), int(hx + 5))] + [(hx + 5, hy + 4), (hx + 6, hy + 3)], mc)   # the wide plain mouth
    return face_layer(img, d), (hx, hy - 2)


def blind_newt(fi, f, base='cave'):
    kind = form_kind(f['name']); t = TT(base, kind)
    key = (-0.3, -0.7, 0.6)
    s = Scene(t)
    cave_backdrop(s, t, seed=11)
    rr, rf = rock_of(t)
    # the pool: its far rim of rock, the clear water, pebbles on its floor seen through it, crystals at its edge
    band_wave(s, lambda x: 30 + 3 * math.sin(x * 0.05), 210, C('water', 1 if t['name'] != 'cave_gold' else 2))
    for i, (x, y) in enumerate(scatter_pts(0, 40, 134, 200, 30, 10, 13)):
        c = PC(key=key); m = c.mat('stone', 2, 1 + i % 2); c.form(c.ellipse(x, y, 3 + i % 3, 2), m, sigma=0.8); s.over(render(c, 1))
    cc = C('water', 2)
    for i in range(10):                                                         # caustic lines on the floor
        y0 = 36 + i * 9
        for j, (px, py) in enumerate(curve_pts([(-2, y0 + OY), (40, y0 + 3 + OY), (80, y0 - 2 + OY), (136, y0 + 2 + OY)])):
            if (j // 6) % 3 and 0 <= px < W and 0 <= py < H: s.a[py, px, :3] = cc
    crystal_cluster(s, 14, 34, 20, t, ramp='crystal_blue', first=1, n=4, seed=6)
    crystal_cluster(s, 120, 32, 16, t, ramp='crystal_blue', first=1, n=3, seed=8)
    light_pool(s, 18, 40, 40, 24, t, 'crystal'); light_pool(s, 118, 40, 34, 20, t, 'crystal')
    nw, foc = newt_creature(f, t, key)
    s.over(nw)
    # the surface just over it: level glints across the water
    wg = C(*lift(t, ('water', 4))); wg2 = C(*lift(t, ('light_cool', 1) if t['name'] != 'cave_gold' else ('light_warm', 1)))
    for i, (x, y) in enumerate(scatter_pts(0, 36, 134, 104, 26, 9, 15)): hline(s, x, x + 3 + i % 4, y, wg if i % 3 else wg2)
    calm = Scene(t); calm.set(s.img()); calm_bottom(calm, 116, 2); dark_edges(calm, 1, 6)
    return finish(calm.img(), kind, 131, avoid=lambda p: 4 < p[0] < 116 and 26 < p[1] < 96), foc


# =========================================================================== 100. Stalagmite Crab: hiding among the drip stone
def stalag_crab_creature(f, t, key, cx=50.0, base=95.0, sc=1.5):
    """The crab under its boulder of a shell, face on, crouched low so it passes for a cluster of stalagmites: a low wide lumpy shell of
    rock planes with FIVE stone stalagmites growing from its top (the middle one tallest), ringed with pale drip bands; its eight legs
    folded in tight at its sides (four a side, knees up, pointed tips on the floor); the left claw folded shut under the front edge,
    the right claw creeping out along the floor; its two eyes on short stalks raised over the front edge, a dark mouth slit below."""
    dl = t['dl']; amb = t['amb']; layers = []
    P = lambda dx, dy: (cx + dx * sc, base + dy * sc)
    bd = (f['body'], 3, max(1, min(len(PAL.ramp(f['body'])) - 3, f.get('first', 1))))
    sp = (f['spike'], 3, max(1, min(len(PAL.ramp(f['spike'])) - 3, f.get('spike_first', 1))))
    cl = (f['claw'], 3, max(1, min(len(PAL.ramp(f['claw'])) - 3, f.get('claw_first', 1) + 1)))     # a step up: the claw is what catches the light
    # -- the legs, folded in at the sides: knee up and out, then down to a pointed tip on the floor (the far ones darker)
    c = PC(key=key); lm = c.mat(f['leg'], 3, max(1, min(len(PAL.ramp(f['leg'])) - 3, f.get('leg_first', 1) + 1)))
    for sgn in (-1, 1):
        for j in range(3, -1, -1):
            root = P(sgn * (13 + j * 2.4), -6 - j * 0.6); knee = P(sgn * (19 + j * 3.2), -11 + j * 0.8); tip = P(sgn * (22 + j * 3.6), -0.3)
            c.form(c.limbm([root, knee, tip], [2.8 * sc, 2.2 * sc, 0.9 * sc]), lm, amb=amb + 0.1, dl=dl + 0.1 - 0.06 * j, sigma=0.9)
    layers.append(layer(c))
    # -- the five stalagmites on its back, with drip bands
    c = PC(key=key); sm = c.mat(*sp)
    for (dx, h, w_) in ((-14, 20, 8), (-6, 30, 9), (2, 40, 10), (10, 26, 8), (17, 16, 7)):
        x, y = P(dx, -12); h *= sc; w_ *= sc
        cone = c.poly([(x - w_ / 2, y + 2), (x - w_ * 0.2, y - h * 0.6), (x, y - h), (x + w_ * 0.22, y - h * 0.6), (x + w_ / 2, y + 2)])
        c.cylinder(cone, sm, x - w_ / 2, x + w_ / 2, amb=amb)
        for fy in (0.32, 0.6):
            c.add(cone & c.rect(0, y - h * fy - 1, 134, y - h * fy + 0.4), 0.25)
    layers.append(layer(c))
    # -- the rock shell: lumpy planes, a darker underside band at the front with the mouth slit
    c = PC(key=key); bm = c.mat(*bd)
    rock = c.poly([P(-24, -3), P(-25, -10), P(-18, -18), P(-6, -21), P(8, -20), P(20, -16), P(25, -9), P(24, -3), P(14, -1), P(-14, -1)])
    c.plane(rock, bm, (0.2, -0.3, 0.9), amb=0.35)
    c.plane(rock & c.poly([P(-25, -10), P(-18, -18), P(-6, -21), P(-2, -12), P(-14, -8)]), bm, (-0.7, -0.6, 0.4), amb=0.4)
    c.plane(rock & c.poly([P(8, -20), P(20, -16), P(25, -9), P(10, -10)]), bm, (0.8, 0.0, 0.5), amb=0.25)
    c.plane(rock & c.poly([P(-25, -6), P(25, -6), P(24, -3), P(14, -1), P(-14, -1), P(-24, -3)]), bm, (0.0, 0.8, 0.5), amb=0.2)
    if f.get('moss'):
        mo = c.mat(f['moss'], 3, max(1, f.get('moss_first', 1)))
        c.form((c.ellipse(*P(-12, -16), 6 * sc, 2.4 * sc) | c.ellipse(*P(12, -15), 5 * sc, 2 * sc)) & rock, mo, sigma=0.8)
    layers.append(layer(c))
    # -- the left claw folded shut under the front edge; the right claw creeping out along the floor; the eye stalks
    c = PC(key=key); cm = c.mat(*cl); bm = c.mat(*bd)
    c.form(c.limbm([P(-12, -4), P(-17, -2.6)], [3.4 * sc, 3.0 * sc]), cm, amb=amb, dl=dl - 0.04, sigma=1.0)
    fold = c.ellipse(*P(-9, -2.2), 5.4 * sc, 2.4 * sc)
    c.form(fold, cm, amb=amb, dl=dl, sigma=1.2)
    c.paint(c.rect(P(-13, 0)[0], P(0, -2.4)[1], P(-5, 0)[0], P(0, -1.8)[1]) & fold, cm, 0.2)      # the shut pincer's seam
    c.form(c.limbm([P(18, -4), P(28, -5), P(34, -3)], [4.4 * sc, 3.8 * sc, 3.4 * sc]), cm, amb=amb, dl=dl, sigma=1.0)
    palm = c.ellipse(*P(38, -4), 5 * sc, 3.6 * sc)
    c.form(palm, cm, amb=amb, dl=dl + 0.06, sigma=1.2)
    c.form(c.poly([P(41, -7), P(47, -8.5), P(44, -5)]) | c.poly([P(41, -2), P(46.5, -1), P(43, -4)]), cm, amb=amb, dl=dl + 0.04, sigma=0.6)
    for sgn in (-1, 1):
        x0, y0 = P(sgn * 5, -18); x1, y1 = P(sgn * 6, -26)
        c.form(c.limbm([(x0, y0), (x1, y1)], [2.6, 2.2]), cm, amb=0.5, dl=dl + 0.25, sigma=0.6)       # lit by the shaft
    layers.append(layer(c))
    rc = {'cave': 'light_cool', 'cave_gold': 'light_warm'}.get(t['name'])
    img = creature(layers, rim=dict(dx=-0.4, dy=-1.0, col=rc, up=1, width=1))
    d = PC(key=key); ec = C(*f['eye']); dk = C('ink', 0) if f['eye'][0] != 'ink' else C('salt', 4)
    eyes = []
    for sgn in (-1, 1):
        x1, y1 = P(sgn * 6, -26); x0 = int(round(x1)) - 1; y0 = int(round(y1)) - 2
        d.dots([(x0 + i, y0 + j) for i in range(3) for j in range(3)], ec)
        d.dots([(x0 + 1, y0 + 1)] if f['eye'][0] != 'ink' else [(x0 + 2, y0)], dk)
        eyes.append((x0 + 1, y0 + 1))
    mx0, my0 = P(-5, -3.6); mx1, _ = P(5, -3.6)
    d.dots([(x, int(my0)) for x in range(int(mx0), int(mx1) + 1)], PAL.darker(C(bd[0], bd[2]), 2))           # the mouth slit
    return face_layer(img, d), (cx, eyes[0][1])


def stalag_crab(fi, f, base='cave'):
    kind = form_kind(f['name']); t = TT(base, kind)
    key = (-0.5, -0.8, 0.4)                                                      # the shaft of light from a crack above
    s = Scene(t)
    cave_backdrop(s, t, seed=13, k=-0.04)
    rr, rf = rock_of(t)
    stalactites(s, t, [(14, -22, 18, 8), (74, -22, 24, 9), (108, -22, 14, 6), (124, -22, 26, 9)], ramp=rr, first=rf)
    cave_floor(s, t, lambda x: 84 + 1.5 * math.sin(x * 0.06), seed=8)
    # real stalagmites round it: a little forest, near and far
    stalagmites(s, t, [(104, 82, 34, 10), (116, 84, 22, 8), (128, 86, 44, 11), (94, 84, 16, 6)], ramp=rr, first=rf + 1, rings=True)
    stalagmites(s, t, [(6, 88, 30, 9), (16, 90, 18, 7)], ramp=rr, first=rf + 1, rings=True)
    sh_col = 'light_warm' if t['name'] == 'cave_gold' else ('light_cool' if t['name'] == 'cave' else 'magic_violet')
    cr, foc = stalag_crab_creature(f, t, key)
    shaft(s, 34, 12, 48, 34, y0=-22, y1=96, k=1)
    shaft(s, 76, 5, 104, 18, y0=-22, y1=96, k=1)                                  # a second, thinner crack: its light falls on the claw
    s.set(shadow_on(s.img(), 52, 96, 44, 2.6, k=1))
    s.over(cr)
    shaft(s, 34, 12, 48, 34, y0=-22, y1=96, k=1, mask_only=mask_of(cr))
    shaft(s, 76, 5, 104, 18, y0=-22, y1=96, k=1, mask_only=mask_of(cr))
    stalagmites(s, t, [(122, 104, 26, 9), (112, 106, 14, 6), (4, 106, 20, 7)], ramp=rr, first=rf + 1, rings=True)
    drops = [(30, 6), (32, 20), (36, 34), (74, 10), (76, 30)]
    img = motes(s.img(), drops, [C('water', 5)], 'dot')
    calm = Scene(t); calm.set(img); calm_bottom(calm, 116, 2); dark_edges(calm, 1, 6)
    cm_ = mask_of(cr)
    return finish(calm.img(), kind, 137, avoid=lambda p: cm_[min(H - 1, max(0, int(p[1] + OY))), min(W - 1, max(0, int(p[0])))] or (20 < p[0] < 90 and 30 < p[1] < 98)), foc


# =========================================================================== 101. Deep Slime: hopping up a crystal stair
def gloom_creature(f, t, key, cx=82.0, cy=40.0, sc=1.25):
    """The slime in mid-hop up the stair, facing left: stretched taller and narrower in the air (the same volume), a soft deep-blue
    body, a darker core low inside, two eyes and a small mouth on its front (to the left), ONE large cut gem half sunk in its top, pale
    and faceted and pointed, glowing."""
    dl = t['dl']; amb = t['amb'] + 0.06; layers = []
    bd = (f['body'], 4, max(1, min(len(PAL.ramp(f['body'])) - 4, f.get('first', 1))))
    gm_ = (f['gem'], 3, max(1, min(len(PAL.ramp(f['gem'])) - 3, f.get('gem_first', 1))))
    c = PC(key=key); bm = c.mat(*bd)
    body = c.ellipse(cx, cy, 16 * sc, 21 * sc) | c.ellipse(cx + 1, cy + 10 * sc, 15 * sc, 13 * sc)
    L = c.shade(body, amb=amb, sigma=6.0); c.paint(body, bm, L, dl)
    c.add(c.ellipse(cx + 3, cy + 12 * sc, 9 * sc, 7 * sc) & body, -0.14)
    if f.get('spots'):
        sp = c.mat(f['body'], 2, max(1, bd[2] + 2))
        for (dx, dy, r) in ((-8, -6, 2), (6, 2, 2.4), (-4, 10, 1.8), (9, -10, 1.6)): c.paint(c.ellipse(cx + dx, cy + dy, r, r) & body, sp, 0.6)
    layers.append(layer(c))
    c = PC(key=key); gm = c.mat(*gm_)
    gx, gy = cx + 2, cy - 18 * sc - 2
    left = c.poly([(gx - 7, gy + 5), (gx - 4, gy - 4), (gx, gy - 12), (gx, gy + 6)]); right = c.poly([(gx, gy - 12), (gx + 4, gy - 4), (gx + 7, gy + 5), (gx, gy + 6)])
    c.plane(left, gm, (-0.6, -0.5, 0.6), amb=0.5); c.plane(right, gm, (0.6, -0.2, 0.7), amb=0.4)
    c.plane(c.poly([(gx - 4, gy - 4), (gx, gy - 12), (gx + 4, gy - 4), (gx, gy - 1)]), gm, (-0.2, -0.9, 0.4), amb=0.6)
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, max(1, f.get('horns_first', 1)))
        for dx in (-13, 12): c.form(c.poly([(cx + dx - 2.4, cy - 18), (cx + dx + (1 if dx > 0 else -1) * 2, cy - 29), (cx + dx + 2.4, cy - 18)]), hn, sigma=0.7, dl=0.1)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.0, dy=-1.0, col=f['gem'], up=1, width=1))
    d = PC(key=key); ec = C(*f['eye'])
    for (ex, ey) in ((cx - 15, cy - 2), (cx - 4, cy - 3)):
        d.dots([(ex, ey), (ex + 1, ey), (ex + 2, ey), (ex, ey + 1), (ex + 1, ey + 1), (ex + 2, ey + 1), (ex, ey + 2), (ex + 1, ey + 2), (ex + 2, ey + 2), (ex + 1, ey + 3)], ec)
        d.dot(ex + 2, ey, C('salt', 4) if f['eye'][0] != 'salt' else C('ink', 0))
    d.dots([(cx - 11, cy + 7), (cx - 10, cy + 8), (cx - 9, cy + 8), (cx - 8, cy + 8), (cx - 7, cy + 7)], C('ink', 1))
    sc_ = C(f['shine'], f.get('shine_s', 3) if f['shine'] != 'foam' else 2)
    d.dots([(cx - 11, cy - 17), (cx - 10, cy - 18), (cx - 9, cy - 18), (cx - 12, cy - 16)], sc_)
    return face_layer(img, d), (cx - 8, cy - 1), (gx, gy - 4)


def gloom_slime(fi, f, base='cave'):
    kind = form_kind(f['name']); t = TT(base, kind)
    key = (0.1, -0.9, 0.5)                                                       # its own gem, above it
    s = Scene(t)
    cave_backdrop(s, t, seed=17, k=-0.06)
    cr = 'crystal_blue'
    # the crystal stair climbing up to the left: slabs of crystal, each a lit top edge, a dark glassy front with facet lines, a glint
    for i, (x, y, w_) in enumerate(((92, 90, 44), (62, 80, 34), (34, 70, 32), (6, 60, 32), (-22, 50, 32))):
        c = PC(key=(-0.3, -0.8, 0.5)); m = c.mat(cr, 3, 1); fm_ = c.mat('water', 3, 1)
        top = c.poly([(x, y), (x + w_, y), (x + w_ - 3, y + 4), (x + 3, y + 4)])
        front = c.poly([(x + 3, y + 4), (x + w_ - 3, y + 4), (x + w_ - 3, 130), (x + 3, 130)])
        c.plane(top, m, (-0.2, -0.95, 0.3), amb=0.35)
        c.plane(front, fm_, (0.1, 0.3, 1.0), amb=0.05)
        for j in range(3):                                                     # facet lines down the glassy front
            fx = x + 6 + j * (w_ - 12) / 2.0
            for px, py in line_pts(fx, y + 5 + OY, fx + 3 - j * 3, y + 26 + OY):
                if 0 <= px < W and 0 <= py < H and front[py, px]: c.l[py, px] += 0.5 if (py - y - OY) < 14 else 0.3
        s.over(single(c, 3))
    crystal_cluster(s, 120, 90, 18, t, ramp=cr, first=1, n=3, seed=2)
    sl, foc, gem = gloom_creature(f, t, key)
    gk = 'gem'
    light_pool(s, gem[0], gem[1] + 24, 44, 38, t, gk)
    s.set(shadow_on(s.img(), 84, 91, 16, 1.8, k=1))                              # its shadow on the step below: it is in the air
    s.over(sl)
    calm = Scene(t); calm.set(s.img()); calm_bottom(calm, 116, 2); dark_edges(calm, 1, 6)
    return finish(calm.img(), kind, 139, avoid=lambda p: 50 < p[0] < 110 and 0 < p[1] < 70), foc


# =========================================================================== 102. Tunnel Worm: bursting out of the wall at us
def worm_creature(f, t, key, hole=(104.0, 16.0), head=(66.0, 57.0), rh=29.0):
    """The worm bursting out of the wall at us, its head turned square on: the body leaves the hole at the upper right and swings down
    and toward us in soft rings (each ring nearer and bigger than the last, darker along the top, a paler saddle band a third of the
    way back, short stiff bristles along the lower sides); the head end is a round mouth as wide as the body, its pale lip ringed with
    pale pointed teeth (long and short in turn) pointing forward and in, a second smaller ring deeper in, the throat dark and running
    back toward the hole (no gore); no eyes, no limbs."""
    dl = t['dl']; amb = t['amb']; layers = []
    bd = (f['body'], 3, max(1, min(len(PAL.ramp(f['body'])) - 3, f.get('first', 1))))
    q = PC().curve([hole, (hole[0] - 1, hole[1] + 12), (hole[0] - 10, hole[1] + 25), (hole[0] - 23, hole[1] + 35), head], 12)
    acc = [0.0]
    for i in range(1, len(q)): acc.append(acc[-1] + math.hypot(q[i][0] - q[i - 1][0], q[i][1] - q[i - 1][1]))
    nseg = 8
    for i in range(nseg):                                                         # the rings, far (in the hole) to near (the head)
        u = i / (nseg - 1.0); j = int(np.searchsorted(acc, u * acc[-1])); j = min(j, len(q) - 1)
        x, y = q[j]; r = 13.0 + (rh - 13.0) * u ** 1.25
        c = PC(key=key); bm = c.mat(*bd)
        ring = c.ellipse(x, y, r, r * 0.95)
        L = c.shade(ring, amb=amb, sigma=max(3.0, r * 0.3)); c.paint(ring, bm, L, dl - 0.05 * (nseg - 1 - i) / (nseg - 1.0))
        c.add(ring & c.rect(0, -40, 134, y - r * 0.5), -0.1)                      # darker along the top
        if i == nseg - 3 and f.get('belly'):                                      # the saddle band, a third of the way back
            bl = c.mat(f['belly'], 2, max(1, f.get('belly_first', 1))); c.paint(ring, bl, L, dl)
        if f.get('marks') and i < nseg - 1 and i != nseg - 3:
            mk = c.mat(f['marks'], 2, max(1, f.get('marks_first', 1)))
            c.paint((c.ellipse(x + r * 0.35, y - r * 0.62, r * 0.16, r * 0.1) | c.ellipse(x - r * 0.1, y - r * 0.72, r * 0.12, r * 0.08)) & ring, mk, 0.5)
        if i < nseg - 1:
            for ang in (0.55, 0.85, 1.15, 2.05, 2.35):                           # stiff bristles along its lower sides
                bx, by = x + math.cos(ang) * r * 0.98, y + math.sin(ang) * r * 0.93
                c.form(c.limbm([(bx, by), (bx + math.cos(ang) * 3.0, by + math.sin(ang) * 3.0)], [1.6, 1.0]), bm, sigma=0.5, dl=dl - 0.12)
        layers.append(layer(c))
    # -- the head: the lip, the dark mouth with its throat running back toward the hole, two rings of teeth
    hx, hy = head; mx, my = hx - 3.0, hy + 2.0; rx, ry = rh * 0.69, rh * 0.64
    c = PC(key=key); bm = c.mat(*bd)
    lm = c.mat(f['lip'], 3, max(1, min(len(PAL.ramp(f['lip'])) - 3, f.get('lip_first', 1)))); im = c.mat('ink', 3, 1); tm = c.mat('salt', 3, 2)
    disc = c.ellipse(hx, hy, rh, rh * 0.95)
    for ang in np.linspace(0.45, 2.7, 8):                                        # the head ring's own bristles
        bx, by = hx + math.cos(ang) * rh * 0.98, hy + math.sin(ang) * rh * 0.93
        c.form(c.limbm([(bx, by), (bx + math.cos(ang) * 3.4, by + math.sin(ang) * 3.4)], [1.8, 1.0]), bm, sigma=0.5, dl=dl - 0.12)
    lip = c.ellipse(mx, my, rx + 4.5, ry + 4.2) & disc
    c.form(lip, lm, amb=amb, dl=dl + 0.06, sigma=2.4)
    maw = c.ellipse(mx, my, rx, ry)
    c.paint(maw, im, 0.42)
    for k_ in (1, 2, 3):                                                         # the throat: rings stepping darker back toward the hole
        c.paint(c.ellipse(mx + k_ * 1.8, my - k_ * 1.6, rx - k_ * 4.2, ry - k_ * 3.9) & maw, im, 0.42 - 0.12 * k_)
    teeth = 16
    for j in range(teeth):
        a = j / float(teeth) * math.tau + 0.12
        far = max(0.0, math.cos(a - math.radians(-40)))                          # teeth on the far side (toward the body) foreshorten
        ln = (7.4 if j % 2 == 0 else 5.2) * (1.0 - 0.3 * far); wb = (5.0 if j % 2 == 0 else 3.8)
        bx, by = mx + math.cos(a) * (rx + 0.6), my + math.sin(a) * (ry + 0.6)
        tx, ty = mx + 2.0 + math.cos(a) * (rx - ln), my - 1.6 + math.sin(a) * (ry - ln)
        nx, ny = -math.sin(a), math.cos(a)
        tooth = c.poly([(bx + nx * wb / 2, by + ny * wb / 2), (tx, ty), (bx - nx * wb / 2, by - ny * wb / 2)])
        c.form(tooth, tm, amb=0.35, dl=dl + (0.04 if math.sin(a) < 0.2 else -0.08), sigma=0.8)
    for j in range(9):                                                           # the second ring, deeper in, smaller and darker
        dm = c.mat('stone', 2, 2) if j == 0 else dm
        a = (j + 0.5) / 9.0 * math.tau
        cx_, cy_ = mx + 3.6, my - 3.2; r2x, r2y = rx - 8.6, ry - 8.0
        bx, by = cx_ + math.cos(a) * r2x, cy_ + math.sin(a) * r2y
        tx, ty = cx_ + math.cos(a) * (r2x - 4.6), cy_ + math.sin(a) * (r2y - 4.4)
        nx, ny = -math.sin(a), math.cos(a)
        c.paint(c.poly([(bx + nx * 2.4, by + ny * 2.4), (tx, ty), (bx - nx * 2.4, by - ny * 2.4)]), dm, 0.3)   # in the dark: dimmer
    layers.append(layer(c, min_patch=2))
    img = creature(layers, rim=dict(dx=-1.0, dy=-0.3, col='fire' if t['name'] != 'cave_low' else None, up=1, width=1))
    return img, (mx, my - ry - 2)


def tunnel_worm(fi, f, base='cave'):
    kind = form_kind(f['name']); t = TT(base, kind)
    key = (-0.85, -0.3, 0.45)                                                     # torchlight from the left
    s = Scene(t)
    cave_backdrop(s, t, seed=19)
    rr, rf = rock_of(t)
    hx, hy = 104.0, 16.0
    cave_floor(s, t, lambda x: 98 + 1.5 * math.sin(x * 0.07), seed=12)
    # the wall breaking apart round the hole: cracked plates of rock pushed outward, cracks running off into the wall
    c = PC(key=key, seed=4); m = c.mat(rr, 3, rf + 1)
    for i in range(9):
        a = i / 9.0 * math.tau + 0.3; r0 = 16; r1 = 31 + (i * 5) % 7
        p0 = (hx + math.cos(a) * r0, hy + math.sin(a) * r0 * 0.9); p1 = (hx + math.cos(a + 0.62) * r0, hy + math.sin(a + 0.62) * r0 * 0.9)
        p2 = (hx + math.cos(a + 0.62) * r1, hy + math.sin(a + 0.62) * r1 * 0.9); p3 = (hx + math.cos(a + 0.05) * (r1 - 3), hy + math.sin(a + 0.05) * (r1 - 3) * 0.9)
        c.plane(c.poly([p0, p1, p2, p3]), m, unit([math.cos(a + 0.3) * 0.6, math.sin(a + 0.3) * 0.6 - 0.2, 0.7]), amb=0.25)
    s.over(single(c, 4))
    a_ = np.array(s.img()); ck = C(rr, max(1, rf - 1))
    for (ang, ln) in ((2.5, 30), (3.3, 40), (1.9, 26), (2.9, 22)):              # cracks out into the wall, away from the hole
        x0, y0 = hx + math.cos(ang) * 30, hy + math.sin(ang) * 27
        pts = [(x0, y0), (x0 + math.cos(ang + 0.25) * ln * 0.5, y0 + math.sin(ang + 0.25) * ln * 0.5), (x0 + math.cos(ang - 0.1) * ln, y0 + math.sin(ang - 0.1) * ln)]
        for px, py in curve_pts([(x, y + OY) for x, y in pts]):
            if 0 <= px < W and 0 <= py < H: a_[py, px, :3] = ck
    s.set(Image.fromarray(a_, 'RGBA'))
    s.fill(ellipse_mask(W, H, hx, hy + OY, 17, 15), C('ink', 0))                 # the hole behind the worm
    # the torch on the left wall
    c = PC(key=key); tm = c.mat('wood_dark', 2, 1); fm = c.mat('fire', 3, 2)
    c.form(c.rect(8, 40, 11, 56), tm, sigma=0.6)
    if t['name'] != 'cave_low': flame(c, 9.5, 40, 9, fm)
    else: flame(c, 9.5, 40, 5, fm)
    s.over(single(c, 1))
    light_pool(s, 10, 36, 40, 36, t, 'lamp')
    s.set(shadow_on(s.img(), 64, 100, 26, 2.4, k=1))                              # its shadow on the floor under the head
    wm_, foc = worm_creature(f, t, key, hole=(hx, hy))
    s.over(wm_)
    # rocks spraying outward from the hole, and dust
    rng = np.random.RandomState(7); wmask = mask_of(wm_)
    for i in range(13):
        a = -2.2 + i / 12.0 * 3.4 + rng.rand() * 0.2; r = 26 + rng.rand() * 24
        x = hx + math.cos(a) * r; y = hy + math.sin(a) * r * 0.85
        c = PC(key=key); m = c.mat(rr, 3, rf + 1); sz = 1.8 + rng.rand() * 2.6
        c.plane(c.poly([(x - sz, y), (x, y - sz), (x + sz, y + 0.5), (x, y + sz * 0.8)]), m, (-0.5, -0.6, 0.6), amb=0.3)
        rk = single(c, 1)
        if not (mask_of(rk) & wmask).any(): s.over(rk)
    dust = scatter_pts(0, -10, 134, 100, 30, 8, 9, avoid=lambda p: wmask[min(H - 1, max(0, int(p[1] + OY))), min(W - 1, max(0, int(p[0])))])
    img = motes(s.img(), dust, [C(rr, rf + 3), C('stone', 3)], 'dot')
    calm = Scene(t); calm.set(img); calm_bottom(calm, 116, 2); dark_edges(calm, 1, 6)
    return finish(calm.img(), kind, 149, avoid=lambda p: wmask[min(H - 1, max(0, int(p[1] + OY))), min(W - 1, max(0, int(p[0])))]), foc


PICS = {'cave_bat': (cave_bat, UNDER.CBAT_FORMS), 'ore_crawler': (ore_crawler, UNDER.CRAWL_FORMS), 'blind_newt': (blind_newt, UNDER.NEWT_FORMS),
        'stalag_crab': (stalag_crab, UNDER.STALAG_FORMS), 'gloom_slime': (gloom_slime, UNDER.GLOOM_FORMS), 'tunnel_worm': (tunnel_worm, UNDER.WORM_FORMS)}
