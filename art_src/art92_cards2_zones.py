# 0.92.0 (cards2): region 2's scenery for the card pictures (CARD_ART_BRIEFS.md section D): the Saltwind Coast (sea, surf, sand, rocks,
# tide pools, Gullrest Light, the Wreck of the Marigold, the harbor), Mirefen (still water and its reflections, reeds, willows, lily pads,
# lantern posts, mist, fireflies), Sporehollow (teal twilight, giant mushroom trees, glowing caps and spores) and the caves (rock, drip
# stone, crystals, lamps). Built on the shared vocabulary in art92_cards2_scene.py (times of day, skies, mist); every colour a palette
# step, aerial perspective by paler and cooler steps, never by blending; no dither.
import math
import numpy as np
from PIL import Image
from art92_cards2_kit import *            # noqa: F401,F403
from art92_cards2_scene import *          # noqa: F401,F403
import art92_cards2_scene as SCN

# --------------------------------------------------------------------------- region 2's own hours
# twilight: Sporehollow's all-day teal dusk; cave: underground, near black and cool, lit only by pools from named sources (the
# creature's light rig is dim and cool); cave_low: the same with its lights lower and cooler (the Dusk form underground); cave_gold: the
# Gilded form underground, warm gold light on everything that is lit.
SCN.TIMES.update({
    'twilight': dict(sky=[('cloth_navy', 1, 0.30), ('water_teal', 1, 0.30), ('water_teal', 2, 0.22), ('magic_teal', 1, 0.18)], cloud=('water_teal', 2),
                     far=('water_teal', 2), far2=('moss_fungal', 2), mid=('moss_fungal', 3), grass=('moss_fungal', 2), leaf=('leaf_teal', 1),
                     forest=('moss_fungal', 1), key=(-0.5, -0.7, 0.5), dl=-0.10, rim=(0.85, -0.45, 'magic_teal'), amb=0.20, sun=('magic_teal', 3)),
    'cave': dict(sky=[('basalt', 0, 1.0)], cloud=('basalt', 1), far=('basalt', 1), far2=('basalt', 1), mid=('basalt', 2), grass=('basalt', 2),
                 leaf=('leaf_dark', 1), forest=('basalt', 1), key=(-0.5, -0.7, 0.5), dl=-0.10, rim=(0.85, -0.45, 'light_cool'), amb=0.18,
                 sun=('light_cool', 2)),
    'cave_low': dict(sky=[('basalt', 0, 1.0)], cloud=('basalt', 1), far=('basalt', 0), far2=('basalt', 1), mid=('basalt', 1), grass=('basalt', 1),
                     leaf=('leaf_dark', 0), forest=('basalt', 0), key=(-0.5, -0.7, 0.5), dl=-0.16, rim=(0.85, -0.45, 'magic_violet'), amb=0.15,
                     sun=('light_cool', 1)),
    'cave_gold': dict(sky=[('basalt', 0, 1.0)], cloud=('basalt', 1), far=('basalt', 1), far2=('basalt', 2), mid=('basalt', 2), grass=('basalt', 2),
                      leaf=('leaf_dark', 1), forest=('basalt', 1), key=(-0.7, -0.5, 0.5), dl=-0.02, rim=(0.85, -0.45, 'light_warm'), amb=0.22,
                      sun=('light_warm', 2)),
})


def time_of(base, kind):
    """The hour a form is lit at: the shared rule (Pale brighter, Dusk at dusk, Gilded golden hour), with region 2's underground and
    twilight scenes kept in their own light (Dusk lowers their lights, Gilded warms them to gold)."""
    if base in ('cave', 'cave_low', 'cave_gold'):
        return {'gilded': 'cave_gold', 'dusk': 'cave_low'}.get(kind, 'cave')
    if base == 'twilight':
        return {'gilded': 'gold', 'dusk': 'night'}.get(kind, 'twilight')
    return time_for(base, kind)


def TT(base, kind):
    """The time dict for a form: its hour, its kind, and the scene's base hour (so a scene can tell its gilded light from its own)."""
    t = T(time_of(base, kind), kind); t['base'] = base; return t


def put(s, x, y, col):
    """One pixel straight onto the scene (master coordinates)."""
    x = int(math.floor(x)); y = int(math.floor(y)) + OY
    if 0 <= x < W and 0 <= y < H: s.a[y, x, :3] = col; s.a[y, x, 3] = 255


def hline(s, x0, x1, y, col):
    for x in range(int(round(x0)), int(round(x1)) + 1): put(s, x, y, col)


def band_wave(s, y_at, y_to, col, x0=0, x1=134):
    """Fill from a wavy edge y_at(x) down to y_to (or up, if y_to is above) in one colour."""
    for x in range(max(0, int(x0)), min(W, int(x1))):
        ya = int(round(y_at(x + 0.5) + OY)); yb = int(round((y_to(x + 0.5) if callable(y_to) else y_to) + OY))
        lo, hi = (ya, yb) if ya <= yb else (yb, ya)
        s.a[max(0, lo):min(H, hi), x, :3] = col


# --------------------------------------------------------------------------- the Saltwind Coast
SEA = {   # far (at the horizon), mid, near, deep (the trough under a wave), glint, foam
    'day': dict(far=('water', 6), mid=('water', 5), near=('water', 4), deep=('water', 3), glint=('foam', 1), foam=('foam', 1), foam2=('foam', 0)),
    'gold': dict(far=('water_teal', 5), mid=('water', 4), near=('water', 3), deep=('water', 2), glint=('light_warm', 2), foam=('fur_cream', 4), foam2=('fur_cream', 3)),
    'dawn': dict(far=('petal_blue', 3), mid=('water', 4), near=('water', 3), deep=('water', 2), glint=('cloth_pink', 4), foam=('foam', 0), foam2=('petal_blue', 4)),
    'dusk': dict(far=('crystal_violet', 2), mid=('cloth_navy', 2), near=('cloth_navy', 1), deep=('cloth_navy', 0), glint=('cloth_orange', 3), foam=('petal_violet', 4), foam2=('petal_violet', 3)),
    'night': dict(far=('cloth_navy', 2), mid=('cloth_navy', 1), near=('cloth_navy', 1), deep=('cloth_navy', 0), glint=('light_cool', 1), foam=('petal_blue', 3), foam2=('petal_blue', 2)),
    'storm': dict(far=('slate', 3), mid=('water', 2), near=('water', 1), deep=('water', 0), glint=('light_cool', 1), foam=('snow', 6), foam2=('snow', 4)),
    'overcast': dict(far=('stone', 4), mid=('water', 3), near=('water', 2), deep=('water', 1), glint=('salt', 2), foam=('foam', 0), foam2=('snow', 5)),
}
SAND = {'day': ('sand', 5), 'gold': ('sand', 4), 'dawn': ('sand', 4), 'dusk': ('sand', 2), 'night': ('sand', 1), 'storm': ('sand', 3), 'overcast': ('sand', 4)}


def sea_cols(t):
    d = SEA.get(t['name'], SEA['day']); return {k: C(*lift(t, v)) for k, v in d.items()}


def sea(s, hz, y1, t, seed=1, glints=True, sun_x=None, near_y=None):
    """The open sea from the horizon (hz) down to y1: a far band at the horizon, the mid and near water in long gentle swells, and a
    few short glints (more on the sun's side)."""
    cs = sea_cols(t)
    s.band(hz, y1, cs['near'])
    my = near_y if near_y is not None else hz + (y1 - hz) * 0.45
    band_wave(s, lambda x: my + 1.2 * math.sin(x * 0.08 + seed), hz, cs['mid'])
    band_wave(s, lambda x: hz + 2.0 + 0.6 * math.sin(x * 0.13 + seed * 2), hz, cs['far'])
    if glints:
        pts = scatter_pts(0, hz + 1, 134, y1 - 1, int((y1 - hz) * 1.6), 6, seed)
        for i, (x, y) in enumerate(pts):
            if sun_x is not None and abs(x - sun_x) > 40 and i % 3: continue
            L = 2 + (i * 7) % 4 + int((y - hz) * 0.12)
            hline(s, x, x + L, y, cs['glint'] if (y - hz) < (y1 - hz) * 0.6 else cs['foam2'])


def surf_line(s, y_at, t, x0=0, x1=134, thick=2):
    """The edge of the surf on sand: a wavy line of foam with a thinner, paler second line behind it."""
    cs = sea_cols(t)
    band_wave(s, y_at, lambda x: y_at(x) + thick, cs['foam'], x0, x1)
    for x in range(int(x0), int(x1)):
        if (x // 5) % 3 != 1: put(s, x, y_at(x + 0.5) - 2 + 0.8 * math.sin(x * 0.4), cs['foam2'])


def sand_ground(s, y_at, t, y1=210, wet=None):
    """The beach from a wavy edge down: dry sand, with a darker wet band along the water's edge if `wet` (its depth in px)."""
    r, st = lift(t, SAND.get(t['name'], ('sand', 4)))
    band_wave(s, y_at, y1, C(r, st))
    if wet: band_wave(s, y_at, lambda x: y_at(x) + wet + 1.5 * math.sin(x * 0.07 + 1), C(r, max(1, st - 1)))


def boulder(s, x, y, w, h, t, ramp='stone', first=1, seed=3, key=None, wet=0, moss=None):
    """A sea-worn rock (its foot at y): a few big faceted planes lit from the key, crisp edges, a wet dark foot; outlined."""
    c = PC(key=key or t['key'], seed=seed); m = c.mat(ramp, 3, first); rng = np.random.RandomState(seed)
    pts = []
    for i in range(9):
        a = math.pi + i / 8.0 * math.pi
        rr = 1.0 - 0.18 * rng.rand()
        pts.append((x + math.cos(a) * w / 2 * rr, y + math.sin(a) * h * rr * (0.9 if i in (0, 8) else 1.0)))
    pts = [(x - w / 2, y + 1)] + pts + [(x + w / 2, y + 1)]
    body = c.poly(pts); c.paint(body, m, 0.4)
    c.plane(body & c.poly([(x - w, y - h * 2), (x + w * 0.15, y - h * 2), (x - w * 0.05, y + 2), (x - w, y + 2)]), m, (-0.5, -0.6, 0.6))
    c.plane(body & c.poly([(x + w * 0.15, y - h * 2), (x + w, y - h * 2), (x + w, y + 2), (x - w * 0.05, y + 2)]), m, (0.6, -0.3, 0.7))
    c.plane(body & c.ellipse(x - w * 0.12, y - h * 0.82, w * 0.3, h * 0.28), m, (-0.3, -0.9, 0.4))
    if wet: c.add(body & c.rect(x - w, y - wet, x + w, y + 2), -0.25)
    if moss is not None:
        mm = c.mat(moss[0], 2, moss[1]); c.form(body & c.ellipse(x - w * 0.1, y - h, w * 0.32, h * 0.22), mm, sigma=1.0)
    img = single(c, 3); s.over(img); return body


def lighthouse(s, x, y, h, t, far=True):
    """Gullrest Light far off on its headland: a tapering white tower with two red bands, a dark gallery, a lit lamp room, a cap."""
    w0, w1 = max(3.0, h * 0.26), max(2.0, h * 0.17)
    c = PC(); tower = c.poly([(x - w0 / 2, y), (x - w1 / 2, y - h), (x + w1 / 2, y - h), (x + w0 / 2, y)])
    lit = t['name'] in ('day', 'gold', 'dawn', 'overcast', 'fog')
    body = C('cloth_white', 2 if lit else 1); shade = C('cloth_white', 1 if lit else 0); band = C('cloth_red', 2 if lit else 1)
    s.fill(tower, body); s.fill(tower & c.poly([(x, y), (x, y - h), (x + w1 / 2, y - h), (x + w0 / 2, y)]), shade)
    for fy in (0.3, 0.62):
        s.fill(tower & c.rect(0, y - h * fy - max(1, h * 0.08), 134, y - h * fy), band)
    s.fill(c.rect(x - w1 / 2 - 1, y - h - 1, x + w1 / 2 + 1, y - h + 0.5), C('ui_slate', 1))
    lamp = C('light_warm', 2) if not lit else C('petal_yellow', 4)
    s.fill(c.rect(x - w1 / 2 + 0.5, y - h - 3, x + w1 / 2 - 0.5, y - h - 1), lamp)
    s.fill(c.poly([(x - w1 / 2 - 0.5, y - h - 3), (x, y - h - 5.5), (x + w1 / 2 + 0.5, y - h - 3)]), C('cloth_red', 1))


def headland(s, pts, t, col=None, lit=None):
    """A far headland or island: a flat silhouette (its top lit a step)."""
    c = PC(); m = c.poly(pts); s.fill(m, col or C(*lift(t, t['far2'])))
    if lit is not None: s.fill(m & ~SCN.ridge_mask(c, lambda xx: min([p[1] for p in pts]) + 2.5), lit) if False else None
    return m


def wreck(s, x, y, w, t, col=None, col2=None):
    """The Wreck of the Marigold, far off: a broken hull heeled over in the water, two snapped masts, a torn spar."""
    c = PC(); col = col or C('wood_dark', 1); col2 = col2 or C('wood_dark', 2)
    hull = c.poly([(x - w / 2, y - w * 0.12), (x + w * 0.42, y - w * 0.22), (x + w / 2, y - w * 0.3), (x + w * 0.46, y), (x - w * 0.4, y + 1)])
    s.fill(hull, col); s.fill(hull & c.rect(x - w, y - w * 0.4, x + w, y - w * 0.16), col2)
    for (mx, mh, lean) in ((x - w * 0.1, w * 0.62, -0.18), (x + w * 0.22, w * 0.4, 0.25)):
        for px, py in line_pts(mx, y - w * 0.18 + OY, mx + lean * mh, y - w * 0.18 - mh + OY):
            if 0 <= px < W and 0 <= py < H: s.a[py, px, :3] = col
    sx = x - w * 0.1 - 0.18 * w * 0.45
    for px, py in line_pts(sx - w * 0.14, y - w * 0.5 + OY, sx + w * 0.16, y - w * 0.62 + OY):
        if 0 <= px < W and 0 <= py < H: s.a[py, px, :3] = col


# --------------------------------------------------------------------------- Mirefen
def reflect(s, y_line, y0, y1, k=-1, ripple=True, x0=0, x1=134, cols=None):
    """Still water from y_line down to y1 shows what stands above it (y0..y_line) mirrored, a step darker along its own ramps (k), with
    level ripple lines breaking it every few rows."""
    a = s.a.copy(); L = int(round(y_line + OY))
    for yy in range(L, min(H, int(round(y1 + OY)))):
        src = 2 * L - yy - 1
        if src < int(round(y0 + OY)) or src < 0: break
        s.a[yy, int(x0):int(x1), :3] = a[src, int(x0):int(x1), :3]
    m = np.zeros((H, W), bool); m[L:min(H, int(round(y1 + OY))), int(x0):int(x1)] = True
    s.set(steps(s.img(), m, k))
    if ripple:
        for i, yy in enumerate(range(L + 2, min(H, int(round(y1 + OY))), 3 + (L % 2))):
            off = (i * 13) % 17
            for x in range(int(x0) + off, int(x1), 23):
                ln = 6 + (x * 7) % 9
                rr = np.zeros((H, W), bool); rr[yy, x:min(int(x1), x + ln)] = True
                s.set(steps(s.img(), rr, 1 if (i % 2) else -1))


def reed_clump(s, x, y, h, t, n=5, ramp='reed', first=1, cattail=True, lean=0.0, seed=1, key=None, dark=0):
    """A clump of reeds rooted at (x, y): thin blades, the tallest with a cattail head (bark_dark), lit from the key."""
    c = PC(key=key or t['key'], seed=seed); m = c.mat(ramp, 2, max(1, first - dark)); rng = np.random.RandomState(seed)
    cm = c.mat('bark_dark', 2, 2)
    for i in range(n):
        dx = (i - (n - 1) / 2.0) * 1.6 + rng.rand() - 0.5; hh = h * (0.55 + 0.45 * rng.rand()); ln = lean + (rng.rand() - 0.5) * 0.4
        pts = line_pts(x + dx, y + OY, x + dx + ln * hh, y - hh + OY)
        for j, (px, py) in enumerate(pts):
            if 0 <= px < W and 0 <= py < H: c.m[py, px] = m; c.l[py, px] = 0.35 + 0.6 * j / max(1, len(pts) - 1)
        if cattail and i % 2 == 0 and hh > h * 0.7:
            tx, ty = x + dx + ln * hh * 0.8, y - hh * 0.8
            c.form(c.ellipse(tx + 0.5, ty, 1.2, 2.6), cm, sigma=0.8)
    s.over(render(c, 1)); return c.m >= 0


def lily_pad(s, x, y, r, t, ramp='leaf', first=2, flower=None, seed=1):
    """A lily pad seen at a low angle: a flattened disc with its notch, lit; an optional flower (petal ramp) on it."""
    c = PC(key=t['key'], seed=seed); m = c.mat(ramp, 2, first)
    pad = c.ellipse(x, y, r, r * 0.32) & ~c.poly([(x, y), (x + r * 1.2, y - r * 0.12), (x + r * 1.2, y + r * 0.2)])
    c.form(pad, m, depth=0.4, sigma=1.0)
    if flower is not None:
        fm = c.mat(flower, 2, 2)
        c.form(c.ellipse(x - r * 0.2, y - 1.5, 2.2, 1.6), fm, sigma=0.8, dl=0.2)
    s.over(single(c, 2))


def willow(s, x, y, h, w, t, ramp='leaf_dark', first=1, far=1, seed=2):
    """A weeping willow far off: a short trunk and a dome of hanging curtains, one flat value per step back (far 0 near .. 2 far)."""
    c = PC(key=t['key'], seed=seed); n = len(PAL.ramp(ramp)); m = c.mat(ramp, 2, max(1, min(n - 2, first)))
    bm = c.mat('bark_dark', 2, 1)
    c.form(c.poly([(x - 1.5, y), (x - 1, y - h * 0.55), (x + 1, y - h * 0.55), (x + 1.8, y)]), bm, sigma=1)
    dome = c.ellipse(x, y - h * 0.62, w * 0.5, h * 0.34)
    rng = np.random.RandomState(seed)
    for i in range(int(w / 2.6)):
        sx = x - w * 0.48 + i * 2.6 + rng.rand(); top = y - h * 0.62
        dome |= c.rect(sx, top, sx + 2, y - h * (0.08 + 0.12 * rng.rand()))
    c.form(dome, m, depth=0.6, sigma=3.0)
    for i in range(int(w / 3.4)):                                             # the hanging strands: darker lines down the curtain
        sx = int(x - w * 0.45 + i * 3.4 + 1)
        for yy in range(int(y - h * 0.5), int(y - h * 0.12)):
            py = yy + OY
            if 0 <= sx < W and 0 <= py < H and dome[py, sx]: c.l[py, sx] -= 0.28
    img = render(c, 3)
    if far == 0: img = RIG.outline(img, PAL)
    s.over(img); return dome


def lantern_post(s, x, y, h, t, lit=True):
    """A fen lantern post: a dark pole, a cross arm, a hanging lantern with a warm light (lamp colour), its pool on what is behind."""
    c = PC(key=t['key']); pm = c.mat('wood_dark', 2, 1); lm = c.mat('iron', 2, 1)
    c.form(c.rect(x - 1, y - h, x + 1, y), pm, sigma=0.7)
    c.form(c.rect(x, y - h, x + 6, y - h + 1.5), pm, sigma=0.7)
    c.form(c.rect(x + 4, y - h + 1, x + 7, y - h + 7), lm, sigma=0.7)
    img = single(c, 2); s.over(img)
    if lit:
        lx, ly = x + 5.5, y - h + 4.5
        s.set(steps(s.img(), ellipse_mask(W, H, lx, ly + OY, 14, 12) & ~mask_of(img), 1))
        s.set(steps(s.img(), ellipse_mask(W, H, lx, ly + OY, 7, 6) & ~mask_of(img), 1))
        s.fill(c.rect(x + 5, y - h + 2.5, x + 6.5, y - h + 6), C('light_warm', 2))
        put(s, x + 5, y - h + 3, C('fur_cream', 4))
    return img


def fireflies(img, pts, warm=True):
    """Fireflies: a bright pixel with a dim plus round it."""
    a = np.array(img); core = C('petal_yellow', 4) if warm else C('magic_green', 4); halo = C('petal_yellow', 2) if warm else C('magic_green', 2)
    for (x, y) in pts:
        x = int(x); y = int(y) + OY
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= x + dx < W and 0 <= y + dy < H: a[y + dy, x + dx, :3] = halo
        if 0 <= x < W and 0 <= y < H: a[y, x, :3] = core
    return Image.fromarray(a, 'RGBA')


# --------------------------------------------------------------------------- Sporehollow
def giant_mushroom(s, x, y, h, w, t, cap='crystal_violet', cap_first=1, stem='bark_pale', stem_first=1, far=1, spots=None, gills=True, seed=3, glow=None):
    """A giant mushroom tree: a tall pale stalk flaring at the foot, a broad domed cap with pale gills under its rim, an optional
    scatter of glowing spots on the cap. far: 0 near (outlined) .. 2 far (paler, flatter)."""
    c = PC(key=t['key'], seed=seed); sm = c.mat(stem, 2 if far else 3, stem_first); cm = c.mat(cap, 2 if far else 3, cap_first)
    sw = max(2.0, w * 0.14)
    stalk = c.poly([(x - sw / 2 - sw * 0.4, y), (x - sw / 2, y - h * 0.4), (x - sw / 2 + 0.5, y - h + 2), (x + sw / 2 + 0.5, y - h + 2), (x + sw / 2 + 0.6, y - h * 0.4), (x + sw / 2 + sw * 0.5, y)])
    c.cylinder(stalk, sm, x - sw / 2 + 0.5, x + sw / 2 + 0.5, amb=0.3)
    capm = c.ellipse(x, y - h, w / 2, h * 0.2) & c.rect(x - w, y - h - h, x + w, y - h + h * 0.06)
    c.form(capm, cm, depth=0.8, sigma=max(1.5, w * 0.12))
    if gills:
        gm = c.mat(stem, 2, min(len(PAL.ramp(stem)) - 2, stem_first + 1))
        und = c.ellipse(x, y - h + h * 0.05, w / 2 - 1, max(1.2, h * 0.05)) & ~capm
        c.paint(und, gm, 0.4)
    img = render(c, 3)
    if far == 0: img = RIG.outline(img, PAL)
    s.over(img)
    if spots is not None:
        rng = np.random.RandomState(seed)
        for i in range(int(w / 5)):
            sx = x - w * 0.38 + rng.rand() * w * 0.76; sy = y - h - h * 0.14 * rng.rand() - 1
            if capm[int(sy + OY), int(sx)]:
                put(s, sx, sy, spots); put(s, sx + 1, sy, spots)
    return capm


def spores(img, pts, cols):
    """Drifting spores: single soft-bright pixels, every third a 2 px dot."""
    return motes(img, pts, cols, 'dot')


# --------------------------------------------------------------------------- caves
def rock_wall(s, t, ramp='basalt', first=1, seed=3, y0=-22, y1=210, k=0.0, key=None):
    """The dark cave behind everything: big faceted planes of rock, lit only a little from the key (the pools come later)."""
    c = PC(key=key or t['key'], seed=seed); m = c.mat(ramp, 3, first); rng = np.random.RandomState(seed)
    full = c.rect(0, y0, 134, y1); c.paint(full, m, 0.22 + k)
    for i in range(16):
        cx, cy = rng.rand() * 134, y0 + rng.rand() * (y1 - y0); r = 10 + rng.rand() * 16
        blob = c.rell(cx, cy, r * 1.5, r, rng.rand() * 50 - 25) & full
        n = unit([rng.rand() - 0.6, rng.rand() - 0.7, 0.9]); c.plane(blob, m, n, amb=0.12, dl=k - 0.18)
    s.over(render(c, 6))


def stalactites(s, t, specs, ramp='basalt', first=1, key=None, seed=1):
    """Drip-stone hanging from the roof: specs [(x, y_root, length, width)], each a lit cone, outlined."""
    c = PC(key=key or t['key'], seed=seed); m = c.mat(ramp, 3, first)
    for x, y, L, w in specs:
        cone = c.poly([(x - w / 2, y), (x + w / 2, y), (x + w * 0.12, y + L), (x - w * 0.05, y + L)])
        c.cylinder(cone, m, x - w / 2, x + w / 2, amb=0.2)
    img = single(c, 3); s.over(img); return img


def stalagmites(s, t, specs, ramp='basalt', first=1, key=None, seed=1, rings=None):
    """Drip-stone rising from the floor: specs [(x, y_foot, height, width)], lit cones; optional pale drip rings."""
    c = PC(key=key or t['key'], seed=seed); m = c.mat(ramp, 3, first)
    for x, y, L, w in specs:
        cone = c.poly([(x - w / 2, y), (x - w * 0.18, y - L * 0.6), (x, y - L), (x + w * 0.2, y - L * 0.6), (x + w / 2, y)])
        c.cylinder(cone, m, x - w / 2, x + w / 2, amb=0.2)
        if rings:
            for fy in (0.3, 0.62):
                c.add(cone & c.rect(0, y - L * fy - 1, 134, y - L * fy), 0.22)
    img = single(c, 3); s.over(img); return img


def crystal_cluster(s, x, y, h, t, ramp='crystal_blue', first=1, n=4, seed=2, lean=0.0, key=None):
    """A cluster of hexagonal crystals growing from (x, y): each a two-faced prism (lit face, shade face) with a pointed tip; outlined."""
    c = PC(key=key or t['key'], seed=seed); m = c.mat(ramp, 3, first); rng = np.random.RandomState(seed)
    for i in range(n):
        a = math.radians(-90 + (i - (n - 1) / 2.0) * 22 + lean * 20 + rng.rand() * 8); L = h * (0.55 + 0.45 * rng.rand()) * (1.0 if i != n // 2 else 1.25)
        w = max(2.0, L * 0.28); ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux
        bx, by = x + (i - (n - 1) / 2.0) * w * 0.6, y
        tip = (bx + ux * L, by + uy * L); sh = (bx + ux * L * 0.78, by + uy * L * 0.78)
        left = c.poly([(bx - nx * w / 2, by - ny * w / 2), (sh[0] - nx * w / 2, sh[1] - ny * w / 2), tip, (bx + ux * L * 0.75, by + uy * L * 0.75), (bx, by)])
        right = c.poly([(bx, by), (bx + ux * L * 0.75, by + uy * L * 0.75), tip, (sh[0] + nx * w / 2, sh[1] + ny * w / 2), (bx + nx * w / 2, by + ny * w / 2)])
        c.plane(left, m, (-0.6, -0.5, 0.6), amb=0.3); c.plane(right, m, (0.6, -0.2, 0.7), amb=0.3)
    img = single(c, 2); s.over(img); return img


def glow_pool(s, x, y, rx, ry, ramp=None, k=2):
    """A pool of light on the scene: rings one and two steps lighter round (x, y); `ramp` recolours the middle to the light's own colour."""
    s.set(steps(s.img(), ellipse_mask(W, H, x, y + OY, rx, ry), 1))
    if k > 1: s.set(steps(s.img(), ellipse_mask(W, H, x, y + OY, rx * 0.58, ry * 0.58), 1))
    if ramp is not None: s.set(to_ramp(s.img(), ellipse_mask(W, H, x, y + OY, rx * 0.3, ry * 0.3), ramp))


def dark_edges(s, k=1, depth=10):
    """A vignette in palette steps: the picture's edges a step darker (underground and night scenes)."""
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy))
    s.set(steps(s.img(), d < depth, -k))


def finish(img, kind, seed, avoid=None, box=(0, -22, 134, 202), n=None):
    """The element's air for Epic and Mythic forms (and gold motes for Gilded), then the palette guard."""
    if kind in ('ember', 'frost', 'storm', 'bloom', 'gilded'):
        img = element_air(img, kind, seed=seed, avoid=avoid, box=box, n=n)
    return snap(img)


def eye(c, x, y, col, w=3, h=3, glint=None, lid=None):
    """A round eye (w x h) of fixed pixels, its glint at the top left, an optional lid line over it (master coordinates)."""
    for dy in range(h):
        for dx in range(w):
            if (dx in (0, w - 1)) and (dy in (0, h - 1)) and w > 3 and h > 3: continue          # round corners only on eyes 4 px and up (a 3 px one would be a plus)
            c.dot(x + dx, y + dy, col)
    if glint is not None: c.dot(x + (1 if w > 2 else 0), y + (1 if h > 2 else 0), glint)
    if lid is not None:
        for dx in range(w): c.dot(x + dx, y - 1, lid)


def face_layer(img, d):
    """Lay a face canvas (eyes, mouths, glints: fixed pixels and thin lines) over a finished creature."""
    a = np.array(img); b = np.array(render(d, 1)); sel = b[..., 3] > 0; a[sel] = b[sel]
    for (x, y), col in d.thin.items():
        if 0 <= x < W and 0 <= y < H: a[y, x, :3] = col; a[y, x, 3] = 255
    return Image.fromarray(a, 'RGBA')


def F(f, key, default=None):
    """A form's (ramp, first step) for a part: f[key] and f[key + '_first'] (or 'first' for the body)."""
    r = f.get(key, default)
    return r, f.get(key + '_first', f.get('first', 1) if key in ('body',) else None)


def mat_of(c, f, key, tones=3, default=None, first=None):
    """A material on canvas c for a form's part, with the world sheet's first step where the form gives one."""
    r = f.get(key, default)
    fs = first if first is not None else f.get(key + '_first', f.get('first') if key in ('body', 'shell', 'bell', 'skin') and key + '_first' not in f else None)
    if key == 'skin' and 'skin_first' in f: fs = f['skin_first']
    n = len(PAL.ramp(r))
    if fs is not None: fs = max(1, min(n - tones, fs if fs > 0 else 1))
    return c.mat(r, tones, fs)
