# 0.92.0 (cards1): Greenmeadow's card pictures (CARD_ART_BRIEFS.md section F, 1-8). Each species: pic(form_index, f) -> the tall
# picture (134 x 224) of that form, its creature drawn in its brief's pose and camera, its colours the world sheet's (the form dicts
# of the region's creature rigs, art92_cr1_*.py), in its scene and light.
import math
import numpy as np
from art92_cards1_kit import *            # noqa: F401,F403
from art92_cards1_scene import *          # noqa: F401,F403
import art92_cr1_hare as HARE
import art92_cr1_boar as BOAR
import art92_cr1_deer as DEER
import art92_cr1_blobs as BLOBS
import art92_cr1_birds as BIRDS
import art92_cr1_bugs as BUGS
import art92_cr1_heavy as HEAVY
import art92_fox as FOX


def eye(c, x, y, col, w=3, h=4, glint=None, lid=None):
    """A round dark eye (w x h), its glint top left (a light pixel or two), an optional lid line over it."""
    for dy in range(h):
        for dx in range(w):
            if (dx in (0, w - 1)) and (dy in (0, h - 1)) and w > 2 and h > 2: continue
            c.dot(x + dx, y + dy, col)
    if glint is not None: c.dot(x + (1 if w > 2 else 0), y + 1, glint)
    if lid is not None:
        for dx in range(w): c.dot(x + dx, y - 1, lid)


# =========================================================================== 1. Meadow Hopper: mid-bound across a dandelion meadow
def face_layer(img, d):
    """Lay a face canvas (eyes, nose, whiskers: fixed pixels and thin lines) over a finished creature."""
    a = np.array(img); b = np.array(render(d, 1)); sel = b[..., 3] > 0; a[sel] = b[sel]
    for (x, y), col in d.thin.items():
        if 0 <= x < W and 0 <= y < H: a[y, x, :3] = col; a[y, x, 3] = 255
    return Image.fromarray(a, 'RGBA')


def hopper_creature(f, t, leaf_ears=False):
    """The hopper leaping toward the front left, 3/4 to us and a little above the lens: hind legs thrown out behind, forelegs tucked
    under the chest, ears streaming back. The chest is nearest, so the body is short (foreshortened) and we see under the chin."""
    kind = form_kind(f['name']); key = t['key']; dl = t['dl']; amb = t['amb']
    body_r = f['body']; first = f.get('first', 1)
    layers = []
    # -- far side: far hind leg (higher, behind the near one), far foreleg, far ear
    c = PC(key=key); bdf = c.mat(body_r, 3, first)
    c.form(c.limbm([(74, 41), (87, 43), (92, 42)], [8, 5, 4]), bdf, dl=-0.2 + dl, amb=amb)
    c.form(c.limbm([(92, 42), (104, 37.5)], [4, 3]), bdf, dl=-0.2 + dl, amb=amb)
    c.form(c.limbm([(55, 59), (51, 66), (45.5, 68.5)], [5, 3.8, 3.3]), bdf, dl=-0.22 + dl, amb=amb)
    far_ear = c.poly([(44, 36.5), (49, 30), (58, 23), (68, 18.5), (72, 19), (70, 21.5), (61, 27), (52, 33.5), (48, 38)])
    c.form(far_ear, bdf, dl=-0.16 + dl, amb=amb)
    layers.append(layer(c))
    # -- the body: chest, barrel and the high round haunch as one rounded form; pale belly and chest below
    c = PC(key=key); bd = c.mat(body_r, 3, first); bl = c.mat(f['belly'], 2, None)
    tl = c.mat(f['tail'], 2, len(PAL.ramp(f['tail'])) - 3)
    c.ball(c.ellipse(80, 33, 4.6, 4.2), tl, 78.5, 31.5, 5.5, 5.5, amb=0.45)                                   # the white tuft on the rump
    body = c.ellipse(51, 54, 10.5, 9.8) | c.rell(61, 46.5, 14.5, 10.0, -28) | c.ellipse(71, 39.5, 10.0, 9.0)
    L = c.shade(body, amb=amb)
    c.paint(body, bd, L, dl)
    belly = body & (c.rell(55, 60, 15, 7.0, -24) | c.ellipse(48, 60, 8.0, 6.5))
    c.paint(belly, bl, L, dl + 0.12)
    if f.get('stripes'):                                                                                    # Wildmark: dark bars over the back
        sm = c.mat(f['stripes'], 1, 1)
        for x0, y0 in ((58, 37), (64, 33), (70, 30)):
            c.paint(body & c.poly([(x0, y0 - 2), (x0 + 3.0, y0 - 3), (x0 - 2.0, y0 + 9), (x0 - 4.6, y0 + 9)]) & ~belly, sm, 0.5)
    if f.get('spikes'):                                                                                     # Ember: flame spikes down the back
        sp = c.mat(f['spikes'], 3, 2)
        for (x0, y0, h0) in ((55, 40, 6), (61, 35.5, 7.5), (67, 31.5, 7), (73, 30, 5)):
            c.form(c.poly([(x0 - 2.8, y0 + 2), (x0 + 1.2, y0 - h0), (x0 + 3.0, y0 + 1.5)]), sp, dl=0.12, sigma=1.2)
    layers.append(layer(c))
    # -- the near hind leg: the big round thigh, the hock, the long foot stretched out behind (its pale sole toward us)
    c = PC(key=key); bd = c.mat(body_r, 3, first); bl = c.mat(f['belly'], 2, None)
    c.form(c.rell(70, 47, 9.5, 7.5, -22), bd, amb=amb, dl=dl)
    c.form(c.limbm([(74, 50), (86, 54.5)], [6.5, 4.4]), bd, amb=amb, dl=dl - 0.04)
    foot = c.limbm([(86, 54.5), (96, 54), (103, 51.5)], [4.4, 3.8, 3.2])
    if f.get('socks'): sk = c.mat(f['socks'], 2, None); c.form(foot, sk, dl=dl)
    else:
        c.form(foot, bd, amb=amb, dl=dl - 0.04)
        c.paint(foot & c.rell(95, 56.5, 9, 1.6, -8), bl, 0.45 + dl)                                       # the pale sole
    layers.append(layer(c))
    # -- the near foreleg, tucked forward and down under the chest
    c = PC(key=key); bd = c.mat(body_r, 3, first)
    fl = c.limbm([(48, 59), (43, 65.5), (37.5, 67.5)], [5.5, 4.0, 3.4])
    if f.get('socks'):
        sk = c.mat(f['socks'], 2, None); c.form(fl & c.rect(0, 64, 134, 90), sk, dl=dl); c.form(fl & ~c.rect(0, 64, 134, 90), bd, amb=amb, dl=dl)
    else: c.form(fl, bd, amb=amb, dl=dl)
    layers.append(layer(c))
    # -- the head: round skull turned to us, a blunt muzzle low and forward, a cheek of fluff; the near ear rooted on the crown
    c = PC(key=key); bd = c.mat(body_r, 3, first); bl = c.mat(f['belly'], 2, None)
    head = c.rell(36, 44, 10.8, 9.6, -10) | c.ellipse(26.5, 49.5, 6.8, 5.6) | c.ellipse(40, 51, 6.5, 4.6)
    L = c.shade(head, amb=amb)
    c.paint(head, bd, L, dl)
    c.paint(head & (c.ellipse(26, 53.5, 7.0, 3.4) | c.ellipse(36, 55, 9.0, 3.6)), bl, L, dl + 0.14)          # pale chin and cheek
    ear_in = f.get('ear_in'); im = c.mat(ear_in, 2, None) if ear_in else None
    if leaf_ears: ear = c.poly([(38, 38), (41, 30), (49, 22), (59, 15), (66, 12.5), (63, 18), (55, 26), (47, 33.5), (44, 38.5)])
    else: ear = c.poly([(38, 38), (42, 30), (50, 22), (59, 15.5), (65, 12.5), (67, 14), (61, 19.5), (53, 27), (46, 34.5), (44, 38.5)])
    c.form(ear, bd, amb=amb, dl=dl + 0.03)
    if im is not None:
        inner = ear & c.poly([(41, 36.5), (44.5, 30), (51.5, 23.5), (60, 17), (64, 14.5), (62, 17.5), (54, 25), (47, 32), (44, 37.5)])
        c.paint(inner, im, 0.62 + dl * 0.5)                                                                 # the sun through the ear: pink
    if f.get('horns'):                                                                                      # Gilded: two short pale horns on the brow
        hn = c.mat(f['horns'], 3, None)
        c.form(c.poly([(31, 36.5), (29.5, 29.5), (34, 35.5)]) | c.poly([(35, 35), (35.5, 28.5), (38.5, 34.5)]), hn, sigma=1.0)
    layers.append(layer(c))
    img = creature(layers, rim=rim_of(t))
    # -- the face: near eye with its glint and lid, the far eye's sliver past the bridge, nose, mouth, whiskers
    d = PC(key=key); ec = C(*f['eye']); gl = C('petal_white', 4)
    eye(d, 35, 40, ec, 4, 5, glint=gl)
    lidc = PAL.darker(C(body_r, first + 1), 2)
    d.dots([(35, 39), (36, 39), (37, 39)], lidc)
    d.dots([(26, 42), (26, 43)], ec)                                                                        # the far eye: a sliver past the bridge
    d.dots([(20, 48), (21, 48), (20, 49)], C(*f['nose']))
    d.dots([(21, 51), (22, 52)], PAL.darker(C(f['belly'], 1), 1))
    wc = C('petal_white', 3) if kind not in ('pale', 'gilded') else C('stone', 3)
    d.line([(24, 51), (17, 50), (12, 50)], wc); d.line([(24, 52), (18, 54), (14, 56)], wc)
    return face_layer(img, d)


def hopper_scene(t, kind, hz=73):
    s = Scene(t)
    sky(s, hz)
    if kind != 'gilded': clouds(s, [(28, 17, 32, 10), (96, 33, 20, 6)], seed=5)
    else: clouds(s, [(30, 20, 36, 9)], seed=5)
    hills(s, roll(hz - 2, 9, 0.04, 0.6, 3, 0.11), C(*lift(t, t['far2'])))
    windmill(s, 112, hz - 6, 12, body=('stone_warm', 3) if t['name'] in ('day', 'gold', 'dawn') else ('slate', 2),
             roof=('wood_dark', 2), sail=('wood_dark', 1), cloth=('cloth_white', 1) if t['name'] != 'night' else ('slate', 3), ang=28)
    hills(s, roll(hz + 1, 4, 0.06, 2.0, 2, 0.15), C(*lift(t, t['far'])))
    treeline(s, roll(hz + 3.5, 1.5, 0.12, 1.0), t['leaf'][0], t['leaf'][1], seed=7, lobe=3.0)                    # the hedgerow
    gr, gf = lift(t, t['grass'])
    ground(s, hz + 4, C(gr, gf + 2), C(gr, gf + 1), split=roll(hz + 12, 2.5, 0.05, 1.3))
    far_p = scatter_pts(0, hz + 5, 134, hz + 12, 34, 4, 2); near_p = scatter_pts(0, hz + 12, 134, 200, 60, 9, 3)
    yel = C('petal_yellow', 2 if t['name'] in ('night', 'dusk') else 3)
    flowers(s, far_p[::2], yel, size=1)
    flowers(s, [p for p in near_p if (p[0] * 0.07 + p[1] * 0.05) % 2 < 1.1], yel, C('petal_yellow', 1), size=3)
    flowers(s, [p for p in near_p if (p[0] * 0.07 + p[1] * 0.05) % 2 >= 1.1][::2], C('petal_white', 2), C('petal_yellow', 2), size=3)
    grass_tufts(s, scatter_pts(0, hz + 9, 134, 200, 40, 10, 6), gr, max(1, gf), h=5, lean=-0.25, seed=2)
    calm_bottom(s, 112, 2)
    return s


def hopper_fore(t, s, hz=73):
    """The foreground: the burst of seed where it kicked off, a dandelion clock sharp in the bottom right, near blades at the lens."""
    gr, gf = lift(t, t['grass'])
    dandelion_clock(s, 116, 79, 7, 30, t, seed=3)
    fore_blades(s, [(6, 106, 16, 0.25), (12, 106, 11, -0.15), (20, 106, 8, 0.3), (122, 106, 12, -0.3), (128, 106, 18, -0.15), (104, 106, 9, 0.2)],
                gr, max(1, gf - 1), seed=4)


def meadow_hopper(fi, f, base='day'):
    kind = form_kind(f['name']); t = T(time_for(base, kind), kind)
    s = hopper_scene(t, kind)
    cr = hopper_creature(f, t)
    s.set(shadow_on(s.img(), 60, 92, 24, 3.2, k=1, soft=False))                                           # airborne: a soft oval on the grass
    hz = 73
    dandelion_clock(s, 108, hz + 1, 4, 6, t, seed=2, missing=(2.4, 4.6))                                   # the one it kicked off: seed bursting up
    seeds = [(106 - 3.0 * k + 2 * math.sin(k * 2.1), hz - 3 - 4.2 * k + 1.5 * math.cos(k * 1.7)) for k in range(6)] + [(112, hz - 6), (115, hz - 11)]
    s.set(motes(s.img(), seeds, [C('petal_white', 4), C('petal_white', 3)], 'petal'))
    s.over(cr)
    hopper_fore(t, s)
    img = s.img()
    if kind in ('ember', 'frost', 'storm', 'bloom', 'gilded'):
        img = element_air(img, kind, seed=11, avoid=lambda p: abs(p[0] - 34) < 15 and abs(p[1] - 45) < 13)
    return snap(img), (34, 44)



# =========================================================================== 2. Thistle Boar: charging head-down straight at us
def hoof(c, x, y, w, h, mat, dl=0.0):
    """A cloven hoof seen from the front: two rounded toes with a split between them (bottom at y)."""
    m = c.ellipse(x - w * 0.26, y - h / 2, w * 0.3, h / 2) | c.ellipse(x + w * 0.26, y - h / 2, w * 0.3, h / 2)
    c.form(m, mat, dl=dl, sigma=1.0)
    c.l[c.rect(x - 0.5, y - h * 0.8, x + 0.5, y + 1) & m] -= 0.5
    return m


def thistle_tuft(c, x, y, h, leaf_m, lean=0.0, n=3):
    """A thistle tuft on the boar's ridge: a few spiky leaves fanning from one root."""
    out = c.blank()
    for i in range(n):
        a = math.radians(-90 + (i - (n - 1) / 2.0) * 28 + lean * 30); ex, ey = x + math.cos(a) * h, y + math.sin(a) * h
        nx, ny = -math.sin(a), math.cos(a); w = h * 0.28
        m = c.poly([(x - nx * w * 0.6, y - ny * w * 0.6), (x + (ex - x) * 0.5 - nx * w, y + (ey - y) * 0.5 - ny * w), (ex, ey), (x + (ex - x) * 0.5 + nx * w, y + (ey - y) * 0.5 + ny * w), (x + nx * w * 0.6, y + ny * w * 0.6)])
        out |= m
    c.form(out, leaf_m, sigma=1.2, dl=0.05)
    return out


def boar_head_on(f, t, P_):
    """The boar charging at us, nearly head-on (turned a little to its right, our left), low camera: the snout disc and tusks lead,
    the head a broad wedge, the shoulders' hump and its thistle ridge rising behind, one foreleg lifted mid-stride, one planted."""
    key = t['key']; dl = t['dl']; amb = t['amb']; first = f.get('first', 1); B = dict(bounce=0.22)
    layers = []
    # -- behind: far hind leg, the flank going back to the right
    c = PC(key=key); bd = c.mat(f['body'], 3, first); hf = c.mat(f['hoof'], 2, 1)
    c.form(c.limbm([(100, 66), (102, 80), (101, 89)], [8, 6, 5]), bd, dl=dl - 0.22, amb=amb)
    hoof(c, 101, 92, 6, 4, hf, dl=-0.2)
    layers.append(layer(c))
    c = PC(key=key); bd = c.mat(f['body'], 3, first); bl = c.mat(f['belly'], 2, None)
    body = c.ellipse(64, 54, 31, 19) | c.rell(88, 62, 21, 14, 8)
    L = c.shade(body, amb=amb, **B); c.paint(body, bd, L, dl)
    c.paint(body & c.rell(84, 73, 22, 6, 6), bl, L, dl + 0.05)
    if f.get('spots'):
        sp = c.mat(f['spots'], 1, 1)
        for (x0, y0, r0) in ((84, 56, 3), (94, 61, 2.6), (76, 48, 2.4), (100, 54, 2)): c.paint(body & c.ellipse(x0, y0, r0 * 1.3, r0), sp, 0.5)
    layers.append(layer(c))
    # -- the thistle ridge from the crown back over the hump
    c = PC(key=key); rm = c.mat(f['ridge'], 3, f.get('ridge_first')); bud = c.mat(f.get('bud', 'petal_violet'), 2, None)
    for i, (x0, y0, h0) in enumerate(((58, 41, 8), (66, 38, 10), (74, 37, 10), (82, 38, 9), (90, 41, 8), (97, 45, 6))):
        thistle_tuft(c, x0, y0, h0, rm, lean=(i - 2) * 0.25)
        if i in (1, 4): c.ball(c.ellipse(x0 + 1, y0 - h0 + 1.5, 2.2, 2.0), bud, x0, y0 - h0 + 0.5, 2.8, 2.8, amb=0.4)
    layers.append(layer(c))
    # -- the lifted foreleg (its right, our left): knee forward and up, the hoof tucked, its sole toward us
    c = PC(key=key); bd = c.mat(f['body'], 3, first); hf = c.mat(f['hoof'], 2, 1); dk = c.mat(f['dark'], 3, None)
    c.form(c.limbm([(46, 70), (37, 77), (38.5, 81)], [10, 7.5, 6]), bd, amb=amb, dl=dl, **B)
    hoof(c, 39, 85.5, 7, 5, hf)
    layers.append(layer(c))
    # -- the planted foreleg (its left, our right), the hoof on the lane
    c = PC(key=key); bd = c.mat(f['body'], 3, first); hf = c.mat(f['hoof'], 2, 1)
    c.form(c.limbm([(79, 70), (81, 82), (81.5, 88)], [10, 7.5, 6.5]), bd, amb=amb, dl=dl, **B)
    hoof(c, 81.5, 93, 7.5, 5, hf)
    layers.append(layer(c))
    # -- the head: a broad wedge narrowing to the snout, the ears upright, the snout disc toward us
    c = PC(key=key); bd = c.mat(f['body'], 3, first); bl = c.mat(f['belly'], 2, None); dsc = c.mat(f['disc'], 3, None)
    ears = c.poly([(40, 47), (41.5, 30), (51, 43)]) | c.poly([(72, 43), (81, 30), (84, 47)])
    c.form(ears, bd, amb=amb, dl=dl)
    c.paint(ears & (c.poly([(43, 45), (43.5, 34), (48.5, 43)]) | c.poly([(75, 42), (80.5, 34), (81.5, 45)])), dsc, 0.3 + dl)
    head = c.poly([(41, 46), (52, 40), (72, 40), (85, 47), (80, 64), (70, 74), (50, 74), (43, 64)]) | c.ellipse(60, 70, 12, 8)
    L = c.shade(head, amb=amb, **B); c.paint(head, bd, L, dl)
    c.paint(head & c.ellipse(60, 77, 14, 5), bl, L, dl + 0.06)                                   # the pale lower jaw
    disc = c.ellipse(58.5, 71.5, 8.5, 6.2); c.ball(disc, dsc, 56, 69, 9.5, 7.5, amb=0.35)
    c.paint(disc & ~c.ellipse(58.5, 71.5, 7.2, 5.0), dsc, 0.42)                                   # the disc's rim
    layers.append(layer(c))
    # -- the tusks: from the lower jaw, curving up and out, one each side
    c = PC(key=key); tk = c.mat(f['tusk'], 3, len(PAL.ramp(f['tusk'])) - 3)
    c.form(c.limbm(c.curve([(49, 77), (44, 74), (41.5, 66)], 6), [3.6, 2.8, 1.4]), tk, sigma=1.0, dl=0.1)
    c.form(c.limbm(c.curve([(68, 77), (73.5, 74), (76, 66)], 6), [3.6, 2.8, 1.4]), tk, sigma=1.0, dl=0.1)
    layers.append(layer(c))
    if f.get('horns'):                                                                         # Gilded: short pale horns on the brow
        c = PC(key=key); hn = c.mat(f['horns'], 3, None)
        c.form(c.poly([(51, 43), (49, 34), (55, 41)]) | c.poly([(67, 41), (71, 34), (72, 43)]), hn, sigma=1.0)
        layers.append(layer(c))
    img = creature(layers, rim=rim_of(t))
    d = PC(key=key); ec = C(*f['eye']); gl = C('petal_white', 4)
    for ex in (50, 69):                                                                        # small eyes high on the head, under a scowl
        d.dots([(ex, 54), (ex + 1, 54), (ex, 55), (ex + 1, 55)], ec); d.dot(ex, 54, gl)
    brow = PAL.darker(C(f['body'], first), 1)
    d.dots([(47, 51), (48, 51), (49, 52), (50, 52), (51, 52)], brow); d.dots([(72, 51), (71, 51), (70, 52), (69, 52), (68, 52)], brow)
    nos = PAL.darker(C(f['disc'], 1), 1)
    d.dots([(55, 71), (55, 72), (56, 72), (61, 71), (61, 72), (62, 72)], nos)
    d.line([(51, 77), (58, 79), (66, 77)], PAL.darker(C(f['belly'], 1), 1))
    return face_layer(img, d)


def lane_scene(t, hz=64):
    """A meadow lane between two hedgerows running to the horizon, a wheat field beyond, summer sky."""
    s = Scene(t); sky(s, hz)
    clouds(s, [(22, 12, 30, 9), (104, 24, 26, 8)], seed=8)
    hills(s, roll(hz - 1, 5, 0.05, 1.2, 2, 0.13), C(*lift(t, t['far2'])))
    c = PC(); wheat = ridge_mask(c, roll(hz + 1, 1.5, 0.2, 0.3)) & ~ridge_mask(c, lambda x: hz + 8)
    s.fill(wheat, C(*lift(t, ('wheat', 3)))); s.fill(wheat & ~ridge_mask(c, roll(hz + 3, 1, 0.3, 1.1)), C(*lift(t, ('wheat', 4))))
    gr, gf = lift(t, t['grass']); s.band(hz + 8, 210, C(gr, gf + 1))
    vx = 62
    lane = c.poly([(vx - 3, hz + 6), (vx + 3, hz + 6), (134 + 30, 210), (-30, 210)])
    s.fill(lane, C(*lift(t, ('dirt', 5)))); s.fill(lane & c.poly([(vx - 1, hz + 6), (vx + 1, hz + 6), (vx + 28, 210), (vx - 34, 210)]), C(*lift(t, ('dirt', 6))))
    # the hedgerows down both sides, running to the vanishing point: a band of leaf lobes that grows as it nears us
    for side in (-1, 1):
        cc = PC(key=t['key'], seed=3 + side); lr, lf = t['leaf']; m = cc.mat(lr, 3, lf)
        lobes = []; band = cc.blank()
        for i in range(22):
            q = i / 21.0; x = vx + side * (4 + (q ** 1.4) * 84); yb = hz + 5 + q * 10; r = 1.6 + q * 7.5
            lobes.append((x, yb - r * 1.5 + OY, r * 1.2, r)); band |= cc.rect(x - r, yb - r * 1.5, x + r, yb)
        foliage(cc, lobes, m, (vx + side * 50, hz - 2 + OY), (50, 14), rim=0.22, big_k=0.45)
        cc.paint(band & (cc.m < 0), m, 0.22)
        s.over(render(cc, 4))
    flowers(s, scatter_pts(0, hz + 10, 30, 104, 12, 7, 5) + scatter_pts(104, hz + 10, 134, 104, 12, 7, 6), C('petal_white', 3), C('petal_yellow', 3), size=3)
    calm_bottom(s, 110, 2)
    return s


def fence_broken(s, t):
    """The rail fence the boar burst through: posts either side, the rails snapped where it passed, splinters flying."""
    c = PC(key=t['key']); m = c.mat('wood', 3, 1); m2 = c.mat('wood_light', 3, 1)
    for x, y in ((20, 86), (108, 84)): c.form(c.rect(x - 2, y - 24, x + 2, y), m, sigma=1.2)
    for y0 in (66, 76):
        c.form(c.seg((19, y0), (34, y0 - 3), 3.0), m, sigma=1.0); c.form(c.seg((109, y0 - 2), (96, y0 - 6), 3.0), m, sigma=1.0)
    for (x, y, L, a) in ((34, 62, 6, -35), (32, 72, 5, 20), (96, 72, 6, 210), (94, 62, 5, 160)):     # the jagged snapped ends
        r = math.radians(a); c.form(c.seg((x, y), (x + math.cos(r) * L, y + math.sin(r) * L), 1.6), m2, sigma=0.8)
    img = single(c, 2); s.over(img)


def flying_bits(s, t, pts, ramp='dirt', first=1, seed=1, size=2.2):
    """Clods or splinters thrown through the air: small lumps (outlined)."""
    c = PC(key=t['key'], seed=seed); m = c.mat(ramp, 3, first); rng = np.random.RandomState(seed)
    for (x, y) in pts:
        r = size * (0.7 + 0.6 * rng.rand()); c.form(c.rell(x, y, r * 1.2, r, rng.rand() * 90), m, sigma=0.9)
    s.over(single(c, 2))


def dust(s, t, puffs, ramp='dirt', step_=6):
    """Dust kicked up: soft round puffs in the lane's pale colours, lit on top (no outline)."""
    c = PC(key=t['key']); m = c.mat(ramp, 2, min(len(PAL.ramp(ramp)) - 2, step_))
    for (x, y, r) in puffs: c.form(c.ellipse(x, y, r * 1.3, r), m, sigma=r * 0.5, dl=0.1)
    s.over(render(c, 4))


def thistle_boar(fi, f, base='day'):
    kind = form_kind(f['name']); t = T(time_for(base, kind), kind)
    s = lane_scene(t)
    fence_broken(s, t)
    dust(s, t, [(30, 92, 6), (40, 95, 5), (92, 93, 7), (104, 95, 5), (20, 96, 4)])
    s.set(shadow_on(s.img(), 70, 94, 30, 4, k=1))
    s.over(boar_head_on(f, t, BOAR.THISTLE))
    flying_bits(s, t, [(14, 90), (23, 83), (30, 95), (110, 92), (119, 84), (100, 99)], 'dirt', 2, seed=4)
    flying_bits(s, t, [(30, 50), (98, 46), (104, 56)], 'wood_light', 1, seed=6, size=1.6)
    img = s.img()
    if kind in ('ember', 'frost', 'storm', 'bloom', 'gilded'):
        img = element_air(img, kind, seed=12, avoid=lambda p: abs(p[0] - 60) < 22 and abs(p[1] - 62) < 18)
    return snap(img), (60, 60)



# =========================================================================== 3. Clover Stag: calling its herd on a clover hill at golden hour
def antler(c, root, beam, tines, mat, w0=2.6, w1=1.2, dl=0.0):
    """An antler: a curved main beam (control points from the root) and tines [(from_index_t, end_point)], tapering, lit as a rod."""
    pts = c.curve([root] + beam, 8); m = c.limbm(pts, [w0, (w0 + w1) / 2, w1])
    for (tt, end) in tines:
        i = int(tt * (len(pts) - 1)); bx, by = pts[i]; m |= c.limbm([(bx, by), ((bx + end[0]) / 2 + (end[1] - by) * 0.08, (by + end[1]) / 2), end], [w0 * 0.75, w0 * 0.55, w1 * 0.8])
    c.form(m, mat, sigma=1.0, dl=dl); return m


def deer_leg(c, pts, widths, mat, hf, dl=0.0, amb=0.24, hoof_len=3.0):
    """A slim deer leg along its joints, the last segment ending in a small dark hoof."""
    m = c.limbm(pts, widths); c.form(m, mat, dl=dl, amb=amb, sigma=1.2)
    (x0, y0), (x1, y1) = pts[-2], pts[-1]; L = math.hypot(x1 - x0, y1 - y0) or 1; ux, uy = (x1 - x0) / L, (y1 - y0) / L
    hm = c.limbm([(x1 - ux * hoof_len, y1 - uy * hoof_len), (x1, y1)], [widths[-1] + 0.6, widths[-1] + 0.4]); c.form(hm, hf, sigma=0.8, dl=dl * 0.5)
    return m | hm


def small_stag(s, x, y, h, col, facing=1, rim=None):
    """A small far stag drawn straight onto the scene as a clean silhouette in one far colour: a body, four thin legs, a neck,
    a head and two little antlers (and a rim of light along its back when backlit)."""
    k = h / 14.0; f = facing; c = PC()
    body = c.rell(x, y - 8.6 * k, 5.6 * k, 2.6 * k, 0) | c.ellipse(x + f * 3.6 * k, y - 9.0 * k, 2.8 * k, 2.8 * k)
    body |= c.limbm([(x + f * 4.2 * k, y - 10 * k), (x + f * 6.0 * k, y - 13.2 * k)], [2.2 * k, 1.7 * k])
    body |= c.rell(x + f * 7.0 * k, y - 13.4 * k, 2.0 * k, 1.1 * k, f * 18)
    s.fill(body, col)
    for dx in (-4.4, -3.0, 3.0, 4.6):
        for px, py in line_pts(x + f * dx * k, y - 7.6 * k + OY, x + f * (dx + 0.2) * k, y - 0.5 + OY): s.a[py, px, :3] = col
    for d_ in (-0.4, 1.0):
        for px, py in line_pts(x + f * (6.2 + d_) * k, y - 14.2 * k + OY, x + f * (5.6 + d_ * 2.2) * k, y - 17.6 * k + OY): s.a[py, px, :3] = col
    if rim is not None:
        top = body & ~np.roll(body, 1, axis=0)
        s.fill(top & (np.arange(W)[None, :] > x - 6 * k), rim)


def clover_stag_creature(f, t):
    key = t['key']; dl = t['dl']; amb = t['amb']; first = f.get('first', 1)
    anf = f.get('antler_first', 2); layers = []
    # -- far legs (the far fore planted, the far hind), far ear
    c = PC(key=key); bd = c.mat(f['body'], 3, first); hf = c.mat(f['hoof'], 2, 1)
    deer_leg(c, [(73, 64), (71.5, 77), (72, 90)], [5, 3.2, 2.6], bd, hf, dl=dl - 0.22)
    deer_leg(c, [(99, 62), (103, 75), (99.5, 89)], [7, 3.4, 2.6], bd, hf, dl=dl - 0.22)
    c.form(c.poly([(68, 29), (58, 25.5), (55, 27.5), (60, 30.5), (67, 32)]), bd, dl=dl - 0.12, sigma=1.2)
    layers.append(layer(c))
    # -- the body: chest toward us, barrel, rump going away; pale belly, throat and the white rump
    c = PC(key=key); bd = c.mat(f['body'], 3, first); bl = c.mat(f['belly'], 2, None)
    body = c.ellipse(80, 58, 10.5, 11) | c.rell(93, 57, 16, 10, -4) | c.ellipse(106, 55, 9, 9.5)
    L = c.shade(body, amb=amb); c.paint(body, bd, L, dl)
    c.paint(body & (c.rell(92, 66, 16, 4.5, -4) | c.ellipse(78, 64, 7, 5)), bl, L, dl + 0.1)
    c.paint(body & c.ellipse(114, 54, 4.5, 6.5), bl, L, dl + 0.18)                               # the white rump
    if f.get('stripes'):
        sm = c.mat(f['stripes'], 1, 1)
        for x0 in (88, 95, 102): c.paint(body & c.poly([(x0, 46), (x0 + 2.6, 46), (x0 + 0.5, 58), (x0 - 2.0, 58)]), sm, 0.5)
    if f.get('spots'):                                                                          # clover dapples along the back
        sp = c.mat(f['spots'], 2, None)
        for (x0, y0) in ((86, 51), (91, 49.5), (96, 50), (101, 49), (93, 54), (99, 53.5), (105, 52), (88, 55)):
            c.paint(body & c.ellipse(x0, y0, 1.3, 0.9), sp, 0.7)
    if f.get('fins'):                                                                           # Storm: fins down the spine
        fm = c.mat(f['fins'], 3, None)
        for (x0, h0) in ((86, 6), (93, 7), (100, 6)): c.form(c.poly([(x0 - 2.5, 48.5), (x0 + 1.5, 48.5 - h0), (x0 + 3, 48.5)]), fm, sigma=1.0, dl=0.1)
    layers.append(layer(c))
    # -- the near hind leg (hock bending back) and the near foreleg lifted and folded at the wrist
    c = PC(key=key); bd = c.mat(f['body'], 3, first); hf = c.mat(f['hoof'], 2, 1)
    c.form(c.rell(105, 62, 7, 8, -10), bd, dl=dl, amb=amb)
    deer_leg(c, [(105, 63), (110, 76), (105.5, 91)], [6, 3.4, 2.8], bd, hf, dl=dl)
    deer_leg(c, [(80, 65), (78.5, 75), (84, 80.5)], [6, 3.6, 3.0], bd, hf, dl=dl)                # the lifted fore: wrist forward, hoof back and up
    layers.append(layer(c))
    # -- the neck rising to the head turned to us; the near ear out to the side under the antler
    c = PC(key=key); bd = c.mat(f['body'], 3, first); bl = c.mat(f['belly'], 2, None)
    neck = c.limbm([(80, 54), (76, 42), (73.5, 33)], [13, 10, 8])
    L = c.shade(neck, amb=amb); c.paint(neck, bd, L, dl); c.paint(neck & c.rell(74, 46, 4, 9, 15), bl, L, dl + 0.12)   # the pale throat
    head = c.ellipse(72, 30, 7, 6.5) | c.poly([(66, 31), (78, 31), (74.5, 41), (69.5, 41.5)]) | c.ellipse(71.5, 40.5, 4.0, 3.2)
    L2 = c.shade(head, amb=amb); c.paint(head, bd, L2, dl); c.paint(head & c.ellipse(71.5, 42, 4.2, 2.0), bl, L2, dl + 0.12)
    ear = c.poly([(77, 29), (87, 24.5), (91, 25.5), (86, 30.5), (78.5, 33)])
    c.form(ear, bd, dl=dl, sigma=1.2, amb=amb); c.paint(ear & c.poly([(80, 29.5), (87, 26.5), (88.5, 27.5), (84, 30)]), bl, 0.5)
    if f.get('horns'):
        pass
    layers.append(layer(c))
    # -- the antlers (main beam, a brow tine, one higher tine; mirrored)
    c = PC(key=key); an = c.mat(f['antler'], 3, anf)
    antler(c, (69, 24.5), [(66, 17), (61, 9), (58, 2)], [(0.22, (63.5, 18)), (0.62, (55, 8.5))], an, dl=0.05)
    antler(c, (75.5, 24.5), [(78.5, 17), (83.5, 9), (86.5, 2)], [(0.22, (81, 18)), (0.62, (89.5, 8.5))], an, dl=0.05)
    layers.append(layer(c))
    img = creature(layers, rim=rim_of(t, width=2 if t['name'] == 'gold' else 1))
    d = PC(key=key); ec = C(*f['eye']); gl = C('petal_white', 4)
    d.dots([(75, 30), (76, 30), (75, 31), (76, 31), (76, 32)], ec); d.dot(75, 30, gl)                # near eye
    d.dots([(68, 30), (68, 31)], ec)                                                              # far eye, round the face
    d.dots([(70, 42), (71, 42), (72, 42), (73, 42)], C('ink', 1))                                 # the dark nose
    d.dots([(70, 44), (71, 45), (72, 45), (73, 44)], C('ink', 2))                                 # the mouth, a little open: calling
    return face_layer(img, d)


def clover_scene(t, kind, hz=66):
    s = Scene(t); sky(s, hz)
    if t['name'] == 'gold': sun_disc(s, 121, 44, 7, C('petal_yellow', 4), C('light_warm', 2))
    elif kind == 'pale': sun_disc(s, 121, 44, 6, C('fur_cream', 4), None)
    clouds(s, [(26, 16, 34, 9), (98, 30, 22, 6)], seed=12)
    hills(s, roll(hz - 3, 8, 0.035, 2.0, 3, 0.09), C(*lift(t, t['far2'])))
    tree(s, 14, hz, 26, 26, t, leaf=('leaf_dark', 3) if t['name'] != 'night' else ('leaf_dark', 1), seed=21)   # the Elder Oak, far on the left
    hills(s, roll(hz + 2, 4, 0.05, 0.4, 2, 0.13), C(*lift(t, t['far'])))
    gr, gf = lift(t, t['grass']); s.band(hz + 4, 210, C(gr, gf + 1))
    c = PC()
    hc = C(t['forest'][0], max(1, t['forest'][1] + 1)); hr = C('light_warm', 1) if t['name'] == 'gold' else None
    small_stag(s, 25, hz + 9, 13, hc, 1, hr); small_stag(s, 43, hz + 11, 11, hc, -1, hr)
    hill = ridge_mask(c, lambda x: 104 - max(0, (x - 52)) * 0.32 + 4 * math.sin(x * 0.05))
    s.fill(hill, C(gr, gf + 2)); s.fill(hill & ~ridge_mask(c, lambda x: 106 - max(0, (x - 52)) * 0.32 + 4 * math.sin(x * 0.05)), C(gr, gf + 3))
    clov = scatter_pts(0, hz + 8, 134, 200, 80, 6, 9)
    flowers(s, clov[::2], C('petal_white', 3), C('petal_white', 1), size=3)
    flowers(s, clov[1::2], C('leaf_blossom', 4), C('leaf_blossom', 2), size=3)
    calm_bottom(s, 112, 2)
    return s


def clover_stag(fi, f, base='gold'):
    kind = form_kind(f['name']); t = T(time_for(base, kind), kind)
    if t['name'] == 'gold': t['key'] = (-0.25, -0.55, 0.8); t['rim'] = (0.9, -0.5, 'light_warm')     # the sun low behind it: a front fill and a warm rim
    s = clover_scene(t, kind)
    s.set(shadow_on(s.img(), 92, 92, 24, 3.5, k=1))
    s.over(clover_stag_creature(f, t))
    gr, gf = lift(t, t['grass'])
    fore_blades(s, [(8, 106, 12, 0.2), (14, 106, 8, -0.2), (120, 106, 10, -0.25), (126, 106, 14, -0.1)], gr, max(1, gf - 1), seed=7)
    img = s.img()
    if kind in ('ember', 'frost', 'storm', 'bloom', 'gilded'):
        img = element_air(img, kind, seed=13, avoid=lambda p: abs(p[0] - 72) < 14 and abs(p[1] - 33) < 12)
    return snap(img), (73, 33)



def epic_air(img, kind, seed, fx, fy, rx=16, ry=13):
    """The element's air for Epic and Mythic forms, kept off the face."""
    if kind in ('ember', 'frost', 'storm', 'bloom', 'gilded'):
        img = element_air(img, kind, seed=seed, avoid=lambda p: abs(p[0] - fx) < rx and abs(p[1] - fy) < ry)
    return img


# =========================================================================== 4. Dew Slime: landing on a clover leaf, seen from above
def clover_leaflet(c, x, y, L, ang, mat, lit=0.55):
    """One heart-shaped clover leaflet from its base at (x, y), pointing along `ang` degrees: two round lobes with a notch at the tip."""
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux
    m = c.poly([(x, y), (x + ux * L * 0.45 + nx * L * 0.42, y + uy * L * 0.45 + ny * L * 0.42), (x + ux * L * 0.95 + nx * L * 0.12, y + uy * L * 0.95 + ny * L * 0.12),
                (x + ux * L * 0.82, y + uy * L * 0.82), (x + ux * L * 0.95 - nx * L * 0.12, y + uy * L * 0.95 - ny * L * 0.12), (x + ux * L * 0.45 - nx * L * 0.42, y + uy * L * 0.45 - ny * L * 0.42)])
    m |= c.ellipse(x + ux * L * 0.6 + nx * L * 0.25, y + uy * L * 0.6 + ny * L * 0.25, L * 0.33, L * 0.33) | c.ellipse(x + ux * L * 0.6 - nx * L * 0.25, y + uy * L * 0.6 - ny * L * 0.25, L * 0.33, L * 0.33)
    m &= ~c.ellipse(x + ux * L * 1.02, y + uy * L * 1.02, L * 0.1, L * 0.1)
    c.form(m, mat, sigma=L * 0.18, dl=lit - 0.55)
    return m


def dew_scene(t, kind):
    """A clover patch seen from just above, at the scale of a slime: grass blades, three-leaf clovers, out-of-focus flowers."""
    s = Scene(t); gr, gf = lift(t, ('grass_forest', 2 if t['name'] in ('night', 'dusk') else 3)); s.band(-30, 210, C(gr, gf))
    c = PC(key=t['key'], seed=3); bm = c.mat(gr, 3, max(1, gf))
    for (x, y, L, a) in ((6, 40, 60, -80), (20, 104, 70, -70), (118, 0, 50, 100), (128, 100, 80, -100), (2, 150, 50, -60), (110, 160, 50, -110), (40, -22, 40, 70), (90, -22, 40, 110)):
        r = math.radians(a); ex, ey = x + math.cos(r) * L, y + math.sin(r) * L
        c.form(c.limbm([(x, y), ((x + ex) / 2 + 3, (y + ey) / 2), (ex, ey)], [7, 5, 1.5]), bm, sigma=1.6, dl=-0.05)
    s.over(single(c, 3))
    # two big soft flowers at the edges, out of focus: flat clean discs of petal colour
    for (x, y, r, ramp) in ((8, 6, 16, 'leaf_blossom'), (128, 94, 15, 'petal_white')):
        cc = PC(key=t['key']); pm = cc.mat(ramp, 2, len(PAL.ramp(ramp)) - 3)
        cc.form(cc.ellipse(x, y, r, r), pm, sigma=r * 0.4); cc.paint(cc.ellipse(x, y, r * 0.35, r * 0.35), cc.mat('petal_yellow', 2, 2), 0.6)
        s.over(render(cc, 4))
    # the clover the slime lands on: three big leaflets round the middle
    lc = PC(key=t['key'], seed=5); lr = 'leaf'; lm = lc.mat(lr, 3, 2 if t['name'] not in ('night', 'dusk') else 1)
    for (L, a) in ((64, -100), (62, 25), (60, 150)): clover_leaflet(lc, 64, 64, L, a, lm)
    leaf = lc.m >= 0
    img = single(lc, 3)
    s.over(img)
    # the veins: pale lines from the middle out along each leaflet
    vein = C('leaf', 5 if t['name'] not in ('night', 'dusk') else 3)
    for a0 in (-100, 25, 150):
        for da in (0, -18, 18):
            r = math.radians(a0 + da); L = 52 if da == 0 else 34
            for i, (px, py) in enumerate(line_pts(64, 64 + OY, 64 + math.cos(r) * L, 64 + math.sin(r) * L + OY)):
                if i > 18 and leaf[py, px] and 0 <= px < W and 0 <= py < H: s.a[py, px, :3] = vein
    # beads of dew on the leaf
    for (x, y) in ((24, 30), (100, 40), (96, 92), (30, 92), (52, 14), (110, 70)):
        dc = PC(key=t['key']); dm = dc.mat('water_teal', 3, 4); dc.ball(dc.ellipse(x, y, 2.6, 2.3), dm, x - 1, y - 1, 3, 3, amb=0.4)
        s.over(single(dc, 1))
    return s, leaf


def dew_slime_creature(f, t):
    key = t['key']; dl = t['dl']; first = f.get('first', 2)
    layers = []
    c = PC(key=key); bd = c.mat(f['body'], 3, first); core = c.mat(f['core'], 2, f.get('core_first', 1)); sh = c.mat(f['shine'], 2, None)
    body = c.ellipse(64, 60, 27, 15.5) & ~c.rect(0, 70, 134, 300) | c.ellipse(64, 66, 29, 6.5)
    L = c.shade(body, sigma=6, amb=0.3); c.paint(body, bd, L, dl)
    c.paint(body & c.ellipse(64, 70, 29, 4.2), bd, L, dl - 0.25)                                  # the darker skirt at its base
    c.paint(body & c.ellipse(68, 64, 12, 5), core, 0.5 + dl)                                       # the core, low inside
    if f.get('stripes'):
        sm = c.mat(f['stripes'], 1, 2)
        for x0 in (50, 64, 78): c.paint(body & c.poly([(x0 - 2, 46), (x0 + 1, 46), (x0 + 3, 70), (x0, 70)]), sm, 0.5)
    c.paint(c.rell(50, 51, 6.5, 3.2, -25) & body, sh, 0.95)                                        # the wet highlight, upper left
    c.paint(c.ellipse(43, 57, 1.6, 1.6) & body, sh, 0.95)
    if f.get('moss'):                                                                             # Bloom: a cap of moss and a flower on top
        mm = c.mat(f['moss'], 3, None); c.form(c.ellipse(70, 46.5, 10, 3.4), mm, sigma=1.2)
        c.paint(c.ellipse(72, 44, 2.2, 2.0), c.mat('petal_yellow', 2, 2), 0.7)
    layers.append(layer(c))
    if f.get('horns'):
        c = PC(key=key); hn = c.mat(f['horns'], 3, None)
        c.form(c.poly([(54, 47.5), (52, 39), (58, 46)]) | c.poly([(72, 46), (76, 39), (76, 47.5)]), hn, sigma=1.0); layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.8, dy=0.6, col=None, up=1, width=1))
    d = PC(key=key); ink = C('ink', 1) if f['body'] != 'obsidian' else C('petal_yellow', 3)
    for ex in (52, 72):                                                                            # eyes curved in delight: two arcs
        d.dots([(ex - 3, 58), (ex - 2, 57), (ex - 1, 56), (ex, 56), (ex + 1, 57), (ex + 2, 58)], ink)
    d.dots([(60, 61), (61, 62), (62, 62), (63, 62), (64, 62), (65, 61), (61, 63), (62, 64), (63, 64), (64, 63)], C('ink', 2))
    d.dots([(62, 63), (63, 63)], C('berry', 3))                                                    # the open mouth
    d.dots([(46, 61), (47, 61), (80, 61), (81, 61)], C('cloth_pink', 3))                           # cheeks
    return face_layer(img, d)


def splash(s, t, cx, cy, rx, ry, ramp='water_teal', drops=((40, 32), (92, 30), (64, 22), (30, 50))):
    """A crown of dew rising round the landing slime: spikes up from the rim of an ellipse, and a few big drops close above it."""
    c = PC(key=t['key']); m = c.mat(ramp, 3, 4); fm = c.mat('foam', 2, 1)
    crown = c.blank()
    for i in range(15):
        a = math.pi * 0.92 + i / 14.0 * math.pi * 1.16; x = cx + math.cos(a) * rx; y = cy + math.sin(a) * ry * 1.6 - 2
        h = 6 + 4 * abs(math.sin(i * 1.3)); lean = math.cos(a) * 4
        crown |= c.poly([(x - 2.2, y + 2), (x + lean, y - h), (x + 2.2, y + 2)])
        crown |= c.ellipse(x + lean, y - h - 1.5, 1.6, 1.8)
    c.form(crown, m, sigma=1.0, dl=0.1)
    for (x, y) in drops: c.ball(c.ellipse(x, y, 2.4, 2.9), m, x - 1, y - 1, 3, 3.5, amb=0.4)
    c.paint(c.blank() | (crown & c.rect(0, 0, 134, 300) & (c.l > 0.9)), fm, 0.9)
    s.over(single(c, 2))


def dew_slime(fi, f, base='dawn'):
    kind = form_kind(f['name']); t = T(time_for(base, kind), kind)
    s, leaf = dew_scene(t, kind)
    glow = ellipse_mask(W, H, 64, 72 + OY, 34, 10) & leaf                                           # light through the slime: a cyan glow on the leaf
    s.set(steps(s.img(), glow, 1)); s.set(to_ramp(s.img(), ellipse_mask(W, H, 64, 73 + OY, 26, 6) & leaf, 'leaf_teal', 1))
    splash(s, t, 64, 64, 33, 12, drops=((36, 30), (94, 28), (62, 16), (24, 50), (104, 48)))
    s.over(dew_slime_creature(f, t))
    sf = PC(key=t['key']); m = sf.mat('water_teal', 3, 4)
    for (x, y) in ((24, 80), (104, 82)): sf.ball(sf.ellipse(x, y, 2.4, 2.8), m, x - 1, y - 1, 3, 3.5, amb=0.4)   # two drops thrown out in front
    s.over(single(sf, 1))
    img = epic_air(s.img(), kind, 14, 62, 58, 20, 12)
    return snap(img), (62, 59)


# =========================================================================== 5. Bramble Hen: guarding her nest in a hedge tunnel
def bramble(c, pts, mat, berries=(), berry_m=None, leaf_m=None, leaves=()):
    """A bramble stem along a curve with small thorns, ripe blackberries hanging from it, a few leaves."""
    q = c.curve(pts, 10); m = c.limbm(q, [3.0, 2.2]); c.form(m, mat, sigma=0.9)
    for i in range(3, len(q) - 2, 6):
        (x0, y0), (x1, y1) = q[i], q[i + 1]; dx, dy = x1 - x0, y1 - y0; n = math.hypot(dx, dy) or 1
        tx, ty = x0 - dy / n * 2.6, y0 + dx / n * 2.6; c.form(c.poly([(x0 - dx / n, y0 - dy / n), (tx, ty), (x0 + dx / n * 1.4, y0 + dy / n * 1.4)]), mat, sigma=0.6, dl=0.1)
    for (x, y, l) in leaves:
        if leaf_m is not None: leaf_shape(c, x, y, 9, 4, l, leaf_m, lit=0.55)
    for (x, y) in berries:
        if berry_m is None: continue
        for (dx, dy) in ((0, 0), (2, 0.5), (1, 2), (-1, 1.5), (1, -1.5), (3, 2), (0, 3)):
            c.ball(c.ellipse(x + dx, y + dy, 1.4, 1.4), berry_m, x + dx - 0.5, y + dy - 0.5, 1.8, 1.8, amb=0.3)
    return m


def hen_creature(f, t):
    key = t['key']; dl = t['dl']; amb = t['amb']; first = f.get('first', 1); layers = []
    # -- far side: far wing raised behind, the fan tail, far leg
    c = PC(key=key); wg = c.mat(f['wing'], 3, f.get('wing_first', 1)); lg = c.mat(f['leg'], 2, None); bd = c.mat(f['body'], 3, first)
    tail = c.blank()
    for i, a in enumerate((-150, -130, -112, -96)):                                               # the upright fan tail
        r = math.radians(a); tail |= c.rell(36 + math.cos(r) * 9, 52 + math.sin(r) * 13, 4.5, 11, a + 90)
    c.form(tail, wg, sigma=2.5, dl=dl - 0.05, amb=amb)
    c.form(c.poly([(44, 46), (38, 32), (46, 26), (58, 34), (58, 46)]), wg, sigma=2.5, dl=dl - 0.18, amb=amb)   # the far wing, half raised
    c.form(c.limbm([(51, 72), (49, 80), (48, 85)], [3.2, 2.4, 2.2]), lg, sigma=0.8, dl=-0.2)
    for (dx, dy) in ((-4, 0.5), (3.5, 0.5), (-1, 1)): c.form(c.limbm([(48, 85), (48 + dx, 85 + dy)], [1.6, 1.4]), lg, sigma=0.6, dl=-0.2)
    layers.append(layer(c))
    # -- the body: a round puffed bird, breast toward us; pale breast
    c = PC(key=key); bd = c.mat(f['body'], 3, first); bl = c.mat(f['belly'], 2, None)
    body = c.ellipse(57, 59, 19.5, 16.5) | c.ellipse(70, 52, 10, 11)
    L = c.shade(body, amb=amb); c.paint(body, bd, L, dl); c.paint(body & c.ellipse(66, 64, 11, 10), bl, L, dl + 0.06)
    if f.get('spots'):
        sm = c.mat(f['spots'], 2, None)
        for (x0, y0) in ((48, 52), (54, 49), (46, 60), (52, 64), (58, 56), (44, 68)): c.paint(body & c.ellipse(x0, y0, 1.6, 1.2), sm, 0.7)
    layers.append(layer(c))
    # -- the near wing half raised and spread, the near leg stepping forward with its toes
    c = PC(key=key); wg = c.mat(f['wing'], 3, f.get('wing_first', 1)); lg = c.mat(f['leg'], 2, None)
    wing = c.poly([(50, 56), (46, 44), (52, 34), (62, 30), (70, 36), (68, 50), (60, 60)])
    for k_ in range(4):                                                                            # the primaries' ragged edge
        wing |= c.rell(53 + k_ * 4.2, 33.5 - k_ * 0.8 + (k_ == 3) * 2, 2.2, 5.5, 25 + k_ * 8)
    c.form(wing, wg, sigma=3, dl=dl, amb=amb)
    for k_ in range(3): c.l[c.rell(52 + k_ * 5, 46 - k_ * 1.5, 1.0, 7, 30) & wing] -= 0.22       # feather lines
    c.form(c.limbm([(63, 72), (67, 79), (70, 84)], [3.6, 2.6, 2.4]), lg, sigma=0.8)
    for (dx, dy) in ((5, 1), (3, 3), (-1, 2.5), (-3, -0.5)): c.form(c.limbm([(70, 84), (70 + dx, 84 + dy)], [1.8, 1.4]), lg, sigma=0.6)
    if f.get('crystals'):
        cm = c.mat(f['crystals'], 3, None)
        for (x0, h0) in ((44, 7), (50, 9), (56, 7)): c.form(c.poly([(x0 - 2.5, 44 - (x0 - 44) * 0.2), (x0, 44 - h0 - (x0 - 44) * 0.2), (x0 + 2.5, 44 - (x0 - 44) * 0.2)]), cm, sigma=0.8, dl=0.15)
    layers.append(layer(c))
    # -- the head turned 3/4, the comb, the beak open mid-squawk, the wattles
    c = PC(key=key); bd = c.mat(f['body'], 3, first); cb = c.mat(f['comb'], 3, None); bk = c.mat(f['beak'], 3, None)
    comb = c.ellipse(72, 27.5, 3, 3.2) | c.ellipse(76.5, 25.5, 3, 3.4) | c.ellipse(81, 27, 2.8, 3) | c.ellipse(84, 30, 2.2, 2.4) | c.rect(70, 27, 84, 31)
    c.form(comb, cb, sigma=1.2, dl=0.05)
    head = c.ellipse(76, 36, 8, 7.5) | c.ellipse(72, 44, 7, 6)
    L = c.shade(head, amb=amb); c.paint(head, bd, L, dl)
    c.form(c.poly([(83, 34.5), (92, 33), (84, 37.5)]), bk, sigma=0.8, dl=0.05)                   # upper beak
    c.form(c.poly([(83, 39), (90.5, 41.5), (83.5, 41)]), bk, sigma=0.8, dl=-0.1)                  # lower beak, dropped open
    c.form(c.ellipse(81, 45, 2.4, 3.6) | c.ellipse(85, 44.5, 2, 3.2), cb, sigma=1.0)               # two wattles
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.6, dy=-0.9, col='light_warm', up=2, width=1))
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(79, 33), (80, 33), (79, 34), (80, 34)], ec); d.dot(79, 33, C('petal_white', 4))
    d.dots([(78, 32), (79, 31), (80, 31), (81, 32)], PAL.darker(C(f['body'], first), 1))             # a fierce brow
    d.dots([(84, 38), (85, 38), (86, 38)], C('berry', 1))                                         # inside the open beak
    return face_layer(img, d)


def hedge_tunnel(t):
    """Inside a hedge: dark leaf walls, a bright round opening onto the meadow behind the hen, dappled light on the floor."""
    s = Scene(t); dk = lift(t, ('leaf_dark', 1)); s.band(-30, 210, C(*dk))
    c = PC(key=t['key'], seed=4); m = c.mat('leaf_dark', 3, 1)
    rng = np.random.RandomState(4); lobes = []
    for i in range(70):
        x = rng.rand() * 150 - 8; y = rng.rand() * 200 - 30
        if (x - 40) ** 2 / 34 ** 2 + (y - 42) ** 2 / 30 ** 2 < 1: continue
        lobes.append((x, y + OY, 6 + rng.rand() * 5, 5 + rng.rand() * 4))
    foliage(c, lobes, m, (67, 40 + OY), (90, 80), rim=0.25, big_k=0.3)
    # the opening: sky and meadow light beyond
    op = PC(); hole = op.ellipse(40, 42, 32, 28)
    sky_c = C(*lift(t, ('mithril', 5))); s.fill(hole, sky_c)
    s.fill(hole & op.rect(0, 46, 134, 300), C(*lift(t, ('grass_meadow', 6)))); s.fill(hole & op.rect(0, 54, 134, 300), C(*lift(t, ('grass_meadow', 5))))
    s.over(render(c, 4))
    floor = PC(); fl = floor.rect(-2, 76, 136, 300); s.fill(fl, C(*lift(t, ('grass_forest', 2))))
    s.fill(floor.rect(-2, 76, 136, 300) & floor.ellipse(40, 82, 40, 8), C(*lift(t, ('grass_forest', 4))))
    for (x, y, r) in ((16, 92, 5), (98, 86, 6), (112, 98, 4), (70, 100, 5)):                       # sun spots through the leaves
        s.set(steps(s.img(), ellipse_mask(W, H, x, y + OY, r * 1.6, r * 0.6), 1))
    calm_bottom(s, 112, 2)
    return s


def nest(s, t, x, y):
    """A twig nest with three speckled eggs in it."""
    c = PC(key=t['key'], seed=2); tw = c.mat('straw', 3, 1); eg = c.mat('fur_cream', 3, 1)
    for (ex, ey) in ((x - 6, y - 5), (x + 1, y - 6.5), (x + 7, y - 4.5)): c.ball(c.ellipse(ex, ey, 3.4, 4.2), eg, ex - 1.5, ey - 2, 4.5, 5, amb=0.35)
    bowl = c.ellipse(x, y - 1, 15, 4.5) & ~c.ellipse(x, y - 4.5, 12, 3)
    c.form(bowl, tw, sigma=1.5)
    for i in range(9): c.l[c.rell(x - 12 + i * 3, y - 1 + (i % 2), 2.2, 0.7, 30 - i * 7) & bowl] -= 0.25
    img = single(c, 2); s.over(img)
    sp = [(x - 7, y - 6), (x - 5, y - 4), (x + 2, y - 8), (x, y - 5), (x + 7, y - 6), (x + 8, y - 3)]
    s.set(motes(s.img(), sp, [C('cloth_brown', 2)], 'dot'))


def bramble_hen(fi, f, base='day'):
    kind = form_kind(f['name']); t = T(time_for(base, kind), kind)
    s = hedge_tunnel(t)
    s.set(shadow_on(s.img(), 58, 86, 22, 3.5, k=1))
    nest(s, t, 40, 88)
    s.over(hen_creature(f, t))
    c = PC(key=t['key']); st = c.mat('berry', 3, 0); bm = c.mat('obsidian', 3, 1); lm = c.mat('leaf', 3, 1)
    bramble(c, [(-4, 8), (16, 2), (34, 6), (44, -2)], st, berries=((20, 6), (34, 9)), berry_m=bm, leaf_m=lm, leaves=((10, 4, 120), (28, 5, 70)))
    bramble(c, [(138, 14), (118, 4), (102, 8), (92, 0)], st, berries=((112, 8), (100, 12)), berry_m=bm, leaf_m=lm, leaves=((124, 8, 60), (106, 5, 110)))
    s.over(single(c, 2))
    img = epic_air(s.img(), kind, 15, 78, 36, 14, 12)
    return snap(img), (78, 36)


# =========================================================================== 6. Burrow Fox: half out of its burrow at dusk, an egg in its mouth
def fox_creature(f, t):
    """The fox's head and forequarters out of the burrow, 3/4 to us and facing left: a broad triangular head with white cheeks, a short
    muzzle holding the egg, two tall dark-backed ears; the neck and white bib rising out of the hole; both forepaws on its rim."""
    key = t['key']; dl = t['dl']; amb = t['amb']; first = f.get('first', 2); layers = []
    socks = f.get('socks', f['dark'])
    # -- far ear, far foreleg and paw on the rim
    c = PC(key=key); bd = c.mat(f['body'], 3, first); dk = c.mat(f['dark'], 2, None); sk = c.mat(socks, 2, None)
    c.form(c.poly([(94, 34), (101, 12), (108, 32)]), bd, sigma=1.5, dl=dl - 0.15, amb=amb)
    c.paint(c.poly([(99, 21), (101, 12), (104, 21)]), dk, 0.3)
    c.form(c.limbm([(98, 78), (100, 88), (99, 94)], [7.5, 6, 5.5]), sk, sigma=1.4, dl=-0.12)
    c.form(c.ellipse(97.5, 95.5, 6, 3.2), sk, sigma=1.0, dl=-0.1)
    layers.append(layer(c))
    # -- neck and chest rising out of the hole: a column, the white bib down its front
    c = PC(key=key); bd = c.mat(f['body'], 3, first); bl = c.mat(f['belly'], 2, None)
    chest = c.poly([(74, 104), (76, 74), (80, 58), (98, 56), (104, 72), (106, 104)])
    L = c.shade(chest, amb=amb); c.paint(chest, bd, L, dl)
    c.paint(chest & c.poly([(76, 104), (78, 74), (82, 60), (92, 62), (90, 80), (88, 104)]), bl, L, dl + 0.1)
    if f.get('saddle'): c.paint(chest & c.ellipse(103, 64, 6, 9), c.mat(f['saddle'], 2, None), 0.45)
    if f.get('crystals'):
        cm = c.mat(f['crystals'], 3, None)
        for (x0, y0, h0) in ((100, 60, 7), (104, 66, 6)): c.form(c.poly([(x0 - 2, y0), (x0 + 2.5, y0 - h0), (x0 + 3, y0 + 1)]), cm, sigma=0.8, dl=0.15)
    layers.append(layer(c))
    # -- the near foreleg over the rim, its paw on the edge
    c = PC(key=key); bd = c.mat(f['body'], 3, first); sk = c.mat(socks, 2, None)
    leg = c.limbm([(79, 80), (75, 89), (73, 94)], [8, 6.5, 6])
    c.form(leg & ~c.rect(0, 86, 134, 300), bd, amb=amb, dl=dl); c.form(leg & c.rect(0, 86, 134, 300), sk, sigma=1.4)
    c.form(c.ellipse(71.5, 95.5, 6.5, 3.4), sk, sigma=1.0)
    layers.append(layer(c))
    # -- the head: broad cheeks, a short muzzle to the left, the near ear tall
    c = PC(key=key); bd = c.mat(f['body'], 3, first); bl = c.mat(f['belly'], 2, None); dk = c.mat(f['dark'], 2, None)
    ear = c.poly([(78, 36), (81, 11), (93, 30)]); c.form(ear, bd, sigma=1.6, amb=amb, dl=dl)
    c.paint(ear & c.poly([(81.5, 32), (82, 17), (89, 30)]), bl, 0.5); c.paint(ear & c.poly([(80, 20), (81, 11), (85, 18)]), dk, 0.35)
    head = c.ellipse(89, 44, 14, 12.5) | c.poly([(80, 40), (68, 48), (65, 52), (69, 55), (82, 56)]) | c.ellipse(98, 52, 9, 7)
    L = c.shade(head, amb=amb); c.paint(head, bd, L, dl)
    cheek = c.poly([(65, 52), (74, 50), (84, 52), (92, 50), (104, 54), (98, 60), (86, 60), (74, 57), (67, 55)])
    c.paint(head & cheek, bl, L, dl + 0.1)
    layers.append(layer(c))
    # -- the egg, held gently between the jaws
    c = PC(key=key); eg = c.mat('fur_cream', 3, 1)
    c.ball(c.rell(67, 56.5, 5.5, 4.4, -12), eg, 65, 54.5, 6, 5, amb=0.3)
    layers.append(layer(c))
    if f.get('horns'):
        c = PC(key=key); hn = c.mat(f['horns'], 3, None)
        c.form(c.poly([(84, 34), (83, 26), (88, 33)]) | c.poly([(93, 33), (96, 26), (97, 34)]), hn, sigma=1.0); layers.append(layer(c))
    img = creature(layers, rim=dict(dx=-1.0, dy=-0.2, col='cloth_orange' if t['name'] == 'dusk' else None, up=2, width=1))
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(78, 41), (79, 41), (80, 41), (81, 41), (78, 42), (79, 42), (80, 42)], ec); d.dot(79, 41, C('petal_white', 4))   # a sly, half-shut eye
    d.dots([(77, 40), (78, 40), (79, 40), (80, 40), (81, 40), (82, 40), (83, 41)], PAL.darker(C(f['body'], first), 1))
    d.dots([(93, 40), (94, 40), (93, 41), (94, 41)], ec); d.dots([(92, 39), (93, 39), (94, 39), (95, 39)], PAL.darker(C(f['body'], first), 1))
    d.dots([(64, 51), (65, 51), (64, 52), (65, 52)], C('ink', 1))                                    # nose
    d.dots([(64, 56), (66, 59), (70, 58)], C('cloth_brown', 2))                                      # the egg's speckles
    return face_layer(img, d)


def burrow_scene(t, kind, hz=64):
    s = Scene(t); sky(s, hz)
    if t['name'] in ('dusk', 'night'):
        s.set(motes(s.img(), [(18, 6), (44, 14), (60, 4), (110, 10), (30, 26), (124, 30), (94, 22)], [C('petal_white', 3), C('light_cool', 2)], 'dot'))
    hills(s, roll(hz - 2, 5, 0.05, 2.0, 2, 0.14), C(*lift(t, t['far2'])))
    windmill(s, 22, hz - 4, 13, body=('cloth_purple', 1) if t['name'] == 'dusk' else ('slate', 2), roof=('cloth_navy', 1), sail=('cloth_navy', 1), cloth=('cloth_purple', 1) if t['name'] == 'dusk' else ('slate', 3), ang=12)
    c = PC(); hh = c.poly([(40, hz), (40, hz - 7), (46, hz - 11), (52, hz - 7), (52, hz)]); s.fill(hh, C(*lift(t, ('slate', 2))))   # the hen house, far
    hills(s, roll(hz + 2, 3, 0.07, 0.4, 1, 0.15), C(*lift(t, t['far'])))
    gr, gf = lift(t, t['grass']); s.band(hz + 4, 210, C(gr, gf + 1))
    s.fill(c.rect(0, hz + 4, 134, hz + 10) & ~ridge_mask(c, roll(hz + 9, 2, 0.1, 0.5)), C(gr, gf + 2))
    fence(s, [(48, 96, 52), (-14, 92, 40)], (14, 30), t, ramp='wood_dark', first=1)                # the fence post over the burrow
    grass_tufts(s, scatter_pts(0, hz + 6, 134, 104, 30, 9, 4), gr, max(1, gf + 1), h=5, seed=3)
    # the burrow: a dark mouth across the bottom, a rim of thrown-up earth
    rim = PC(key=t['key']); rm = rim.mat('dirt', 3, 2)
    rim.form(rim.ellipse(88, 99, 42, 13) & ~rim.ellipse(88, 101, 34, 9), rm, sigma=3)
    s.over(single(rim, 3))
    s.fill(ellipse_mask(W, H, 88, 101 + OY, 34, 9), C('soil', 0)); s.fill(ellipse_mask(W, H, 88, 102 + OY, 29, 7), C('ink', 0))
    calm_bottom(s, 112, 2)
    return s


def burrow_fox(fi, f, base='dusk'):
    kind = form_kind(f['name']); t = T(time_for(base, kind), kind)
    if t['name'] == 'dusk': t['key'] = (-0.95, -0.2, 0.35)                                      # the low sun from the left: a warm key on the face
    s = burrow_scene(t, kind)
    cr = fox_creature(f, t)
    a = np.array(cr); hole = ellipse_mask(W, H, 88, 101 + OY, 34, 9); hole[:97 + OY] = False; a[hole, 3] = 0; cr = Image.fromarray(a)
    s.over(cr)
    gr, gf = lift(t, t['grass'])
    fore_blades(s, [(4, 106, 18, 0.2), (10, 106, 12, -0.1), (16, 106, 9, 0.3), (126, 106, 16, -0.25), (130, 106, 11, -0.1), (40, 106, 8, 0.1)], gr, max(1, gf), seed=8)
    img = epic_air(s.img(), kind, 16, 82, 44, 16, 12)
    return snap(img), (80, 44)


# =========================================================================== 7. Honey Beetle: hovering at a foxglove with a drop of nectar
def foxglove(c, x0, y0, x1, y1, bell_m, stem_m, n=7, flip=1):
    """A foxglove spike from (x0, y0) up to (x1, y1): tubular bells hanging on one side, biggest at the bottom."""
    pts = c.curve([(x0, y0), ((x0 + x1) / 2 + 3 * flip, (y0 + y1) / 2), (x1, y1)], 10); c.form(c.limbm(pts, [3, 1.5]), stem_m, sigma=0.8)
    for i in range(n):
        q = i / float(n - 1); px, py = pts[int(q * (len(pts) - 1))]; r = 9 - q * 5
        bx, by = px - flip * r * 0.4, py + r * 0.3
        bell = c.rell(bx, by + r * 0.4, r * 0.55, r * 0.95, flip * -25) | c.ellipse(bx - flip * r * 0.15, by + r * 1.15, r * 0.62, r * 0.4)
        c.form(bell, bell_m, sigma=max(1, r * 0.3))
        c.l[c.ellipse(bx - flip * r * 0.15, by + r * 1.2, r * 0.42, r * 0.22) & bell] -= 0.35      # the dark mouth of the bell
    return pts


def beetle_creature(f, t):
    key = t['key']; dl = t['dl']; amb = t['amb']; first = f.get('first', 1); layers = []
    lgc = C(f['leg'], 1)
    # -- the wings: two pairs on the thorax, a blur (two pale positions each), rim-lit by the sun behind
    c = PC(key=key); wg = c.mat(f['wing'], 2, f.get('wing_first', 2))
    veins = []
    for (ang, L, w, dl_) in ((-62, 24, 7.5, -0.15), (-34, 22, 6.5, 0.0), (-112, 19, 6, -0.2), (-140, 16, 5, -0.1)):   # two pairs, a blur of two beats
        r = math.radians(ang); ex, ey = 63 + math.cos(r) * L, 36 + math.sin(r) * L
        c.paint(c.rell((63 + ex) / 2, (36 + ey) / 2, L / 2, w / 2, ang), wg, 0.55 + dl_)
        veins.append(((63 + math.cos(r) * 4, 36 + math.sin(r) * 4), (63 + math.cos(r) * L * 0.85, 36 + math.sin(r) * L * 0.85)))
    for a_, b_ in veins: c.line([a_, b_], C(f['wing'], max(0, f.get('wing_first', 2) - 1)))         # a vein down each wing: wings, not petals
    layers.append(layer(c, 4))
    # -- the far legs (three on the far side, dangling)
    c = PC(key=key); lg = c.mat(f['leg'], 2, 1)
    for pts in ([(58, 46), (54, 56), (56, 62)], [(64, 47), (64, 58), (68, 64)], [(70, 46), (76, 56), (80, 60)]):
        c.form(c.limbm(pts, [2.4, 1.8, 1.6]), lg, sigma=0.6, dl=-0.2)
    layers.append(layer(c))
    # -- the abdomen: banded amber and dark, angled down and back; the thorax; the head with big compound eyes
    c = PC(key=key); sh = c.mat(f['shell'], 3, first); bn = c.mat(f['band'], 3, f.get('band_first', 2))
    ab = c.rell(82, 50, 16, 11.5, 28); L = c.shade(ab, amb=amb); c.paint(ab, sh, L, dl)
    for k_ in range(3): c.paint(ab & c.rell(74 + k_ * 7.5, 46 + k_ * 4, 2.6, 13, 28), bn, L, dl + 0.05)
    c.paint(ab & c.ellipse(97, 58, 3.2, 3), c.mat(f['sting'], 2, None), 0.5)
    th = c.ellipse(63, 42, 10.5, 9.5); c.paint(th, sh, c.shade(th, amb=amb), dl + 0.05)
    c.paint(th & c.rell(64, 37, 7, 4, -10), bn, c.shade(th, amb=amb), dl - 0.05)                    # a fuzzy amber collar
    if f.get('spikes'):
        sp = c.mat(f['spikes'], 3, 2)
        for (x0, y0, h0) in ((76, 40, 6), (83, 42, 6), (90, 46, 5)): c.form(c.poly([(x0 - 2.5, y0 + 1), (x0 + 1, y0 - h0), (x0 + 2.5, y0 + 1)]), sp, sigma=0.8, dl=0.1)
    layers.append(layer(c))
    c = PC(key=key); sh = c.mat(f['shell'], 3, first); ey = c.mat(f['eye'], 3, None)
    head = c.ellipse(48, 46, 9, 8.5); c.paint(head, sh, c.shade(head, amb=amb), dl)
    c.ball(c.ellipse(46, 43, 5, 6), ey, 44, 41, 6, 7, amb=0.35)                                        # the near compound eye
    c.ball(c.ellipse(55, 42, 2.6, 4), ey, 54, 40, 3, 5, amb=0.3, base=-0.1)                            # the far eye, round the head
    if f.get('horns'):
        hn = c.mat(f['horns'], 3, None); c.form(c.poly([(48, 38.5), (46, 31), (51, 38)]), hn, sigma=0.8)
    layers.append(layer(c))
    # -- the near legs: the front pair cradling the nectar drop, the others dangling
    c = PC(key=key); lg = c.mat(f['leg'], 2, 1)
    for pts in ([(56, 48), (48, 54), (44, 58)], [(58, 49), (52, 58), (47, 61)], [(63, 50), (62, 60), (60, 68)], [(69, 49), (73, 58), (73, 66)]):
        c.form(c.limbm(pts, [2.6, 2.0, 1.7]), lg, sigma=0.6)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=0.4, dy=-1.0, col='light_warm', up=2, width=1))
    d = PC(key=key)
    d.line([(46, 38), (42, 30), (36, 27)], lgc); d.line([(50, 38), (49, 29), (44, 24)], lgc)            # two elbowed antennae
    d.dots([(44, 41), (45, 40)], C('petal_white', 4))                                                    # the eye's shine
    return face_layer(img, d)


def nectar(s, t, x, y):
    """The glowing drop of nectar held in the front legs: amber, with a hot centre; its light on the beetle's face and legs."""
    c = PC(key=t['key']); m = c.mat('leaf_gold', 3, 1)
    c.ball(c.ellipse(x, y, 4.2, 4.6), m, x - 1.5, y - 1.5, 5, 5.5, amb=0.45); c.paint(c.ellipse(x - 1, y - 1.5, 1.4, 1.6), c.mat('fire', 2, 4), 0.9)
    s.over(single(c, 1))


def meadow_sky_scene(t, kind):
    """Looking up from among the foxgloves: a bright sky, a second bloom out of focus, clover and grass tips along the bottom."""
    s = Scene(t); sky(s, 104)
    gr0, gf0 = lift(t, t['grass']); s.band(104, 210, C(gr0, gf0 + 1))
    clouds(s, [(30, 20, 30, 10), (110, 54, 26, 8)], seed=14)
    c = PC(key=t['key'], seed=6); stm = c.mat('leaf', 2, 2); bel = c.mat('petal_violet', 3, 2)
    foxglove(c, 20, 140, 26, 40, bel, stm, n=6, flip=-1)
    img = render(c, 3); s.over(steps(img, np.ones((H, W), bool), 1))                                 # far: one step paler and no outline
    gr, gf = lift(t, t['grass'])
    grass_tufts(s, [(x, 104) for x in range(0, 134, 4)], gr, max(1, gf), h=10, seed=5, n=3)
    flowers(s, scatter_pts(0, 110, 134, 200, 40, 9, 3), C('petal_white', 3), C('petal_yellow', 2), size=3)
    calm_bottom(s, 112, 2)
    return s


def honey_beetle(fi, f, base='day'):
    kind = form_kind(f['name']); t = T(time_for(base, kind), kind)
    s = meadow_sky_scene(t, kind)
    c = PC(key=t['key'], seed=3); stm = c.mat('leaf', 3, 1); bel = c.mat('cloth_pink', 3, 1)
    foxglove(c, 120, 130, 104, 62, bel, stm, n=6, flip=1); s.over(single(c, 2))
    s.over(beetle_creature(f, t))
    nectar(s, t, 44, 58)
    s.set(to_ramp(s.img(), ellipse_mask(W, H, 46, 52 + OY, 7, 6) & (np.array(s.img())[..., 3] > 0) & ~ellipse_mask(W, H, 44, 58 + OY, 5, 5.5), 'leaf_gold', 0) if False else s.img())
    img = epic_air(s.img(), kind, 17, 48, 46, 14, 12)
    return snap(img), (48, 45)


# =========================================================================== 8. Pasture Ram: rearing on a dry-stone wall as a storm comes in
def wool_mass(c, lobes, mat, centre, radius, dl=0.0):
    """A woolly fleece: many round lobes lit as one rounded mass (foliage in the kit), the lobes' lower edges a step darker."""
    L = [(x, y + OY, rx, ry) for x, y, rx, ry in lobes]
    return foliage(c, L, mat, (centre[0], centre[1] + OY), radius, rim=0.18, big_k=0.55)


def ram_creature(f, t):
    """Reared up on the wall top, the body nearly upright, weight on both hind legs (hooves planted, hocks bending back), the forelegs
    folded at the wrists, the head tucked so the curled horns aim forward."""
    key = t['key']; dl = t['dl']; amb = t['amb']; first = f.get('first', 1); layers = []
    fc = f['face']; ff = f.get('face_first', 1)
    c = PC(key=key); lg = c.mat(fc, 3, ff); hf = c.mat(f['hoof'], 2, 1)
    deer_leg(c, [(59, 60), (53, 70), (58, 79)], [7, 4, 3.4], lg, hf, dl=dl - 0.2)                   # far hind, planted
    deer_leg(c, [(80, 38), (89, 40), (86, 48)], [5.5, 3.8, 3.2], lg, hf, dl=dl - 0.2)               # far fore, folded
    layers.append(layer(c))
    c = PC(key=key); wl = c.mat(f['wool'], 3, first)
    lobes = []; r = math.radians(-60)
    for i in range(20):
        a_ = i / 20.0 * math.tau; u, v = math.cos(a_) * 16, math.sin(a_) * 9.5
        lobes.append((70 + u * math.cos(r) - v * math.sin(r), 49 + u * math.sin(r) + v * math.cos(r), 4.6, 4.4))
    lobes += [(70, 49, 10, 10), (65, 57, 7, 7), (76, 40, 7, 7)]
    wool_mass(c, lobes, wl, (68, 47), (20, 22))
    if f.get('stripes'):
        sm = c.mat(f['stripes'], 2, None)
        for k_ in range(3): c.paint((c.m == wl) & c.rell(64 + k_ * 5.5, 56 - k_ * 8, 1.8, 13, 30), sm, 0.45)
    if f.get('moss'):
        mm = c.mat(f['moss'], 3, None)
        for (x0, y0) in ((61, 46), (66, 39), (72, 33)): c.form(c.ellipse(x0, y0, 4, 2.4), mm, sigma=1.0)
    layers.append(layer(c))
    c = PC(key=key); lg = c.mat(fc, 3, ff); hf = c.mat(f['hoof'], 2, 1)
    c.form(c.rell(64, 62, 6.5, 8, -20), c.mat(f['wool'], 3, first), sigma=2.5, dl=dl)            # the near haunch in its wool
    deer_leg(c, [(64, 64), (58, 72), (64, 79)], [6.5, 4.2, 3.6], lg, hf, dl=dl)                     # near hind: hock back, hoof on the wall
    deer_leg(c, [(82, 44), (92, 47), (88, 55)], [6.5, 4.2, 3.4], lg, hf, dl=dl)                     # near fore, folded at the wrist
    layers.append(layer(c))
    c = PC(key=key); fm = c.mat(fc, 3, ff); wl = c.mat(f['wool'], 3, first); hn = c.mat(f['horn'], 3, f.get('horn_first', 1))
    head = c.rell(91, 31, 5.5, 9, -35) | c.ellipse(96, 38, 4.2, 3.8)
    c.paint(head, fm, c.shade(head, amb=amb), dl)
    wool_mass(c, [(86, 24, 4, 3.6), (90, 21.5, 4, 3.6), (83, 28, 3.6, 3.6)], wl, (87, 24), (7, 6))
    cx, cy = 84, 30
    pts = [(cx + math.cos(a_) * rr, cy + math.sin(a_) * rr) for a_, rr in zip(np.linspace(-2.2, 3.4, 22), np.linspace(10.5, 3.2, 22))]
    horn = c.limbm(pts, [6, 4.4, 2.6]); c.form(horn, hn, sigma=1.4)
    for i in range(2, len(pts) - 2, 3): c.l[c.ellipse(pts[i][0], pts[i][1], 1.0, 1.0) & horn] -= 0.25
    c.form(c.poly([(80, 25), (75, 22.5), (79, 28)]), fm, sigma=0.8, dl=-0.05)
    layers.append(layer(c))
    img = creature(layers, rim=dict(dx=1.0, dy=-0.2, col=None, up=2, width=2))
    d = PC(key=key); ec = C(*f['eye'])
    d.dots([(93, 30), (94, 30), (95, 30), (94, 31)], ec); d.dots([(94, 30)], C('ink', 0))
    d.dots([(98, 39), (99, 39)], C('ink', 1))
    return face_layer(img, d)


def sheep_far(s, x, y, col, face):
    """A small sheep fleeing in the distance: a round fleece, a dark head and four short legs."""
    c = PC(); m = c.ellipse(x, y - 3.5, 4.5, 3) ; s.fill(m, col)
    s.fill(c.ellipse(x + 4.8, y - 4.5, 1.6, 1.4), face)
    for dx in (-3, -1, 2, 3.5):
        for px, py in line_pts(x + dx, y - 1 + OY, x + dx + 0.5, y + 1 + OY): s.a[py, px, :3] = face


def pasture_scene(t, kind, hz=70):
    s = Scene(t); sky(s, hz)
    cl = PC(key=t['key'], seed=8); r_, f_ = lift(t, t['cloud']); cm = cl.mat(r_, 3, max(1, min(len(PAL.ramp(r_)) - 3, f_ - 1)))
    for i, (x, y, w, h) in enumerate(((20, 14, 44, 12), (70, 6, 50, 13), (118, 22, 34, 10), (46, 30, 40, 9))): blob_cloud(cl, x, y, w, h, cm, i + 3)
    s.over(render(cl, 4))
    if t['name'] == 'storm': s.set(steps(s.img(), ellipse_mask(W, H, 128, 40 + OY, 16, 40), 2))     # the break of sun on the right
    hills(s, roll(hz - 3, 6, 0.05, 0.3, 2, 0.12), C(*lift(t, t['far2'])))
    gr, gf = lift(t, t['grass']); s.band(hz, 210, C(gr, gf + 2))
    for (x, y) in ((22, hz + 6), (30, hz + 5), (14, hz + 8)): sheep_far(s, x, y, C(*lift(t, ('cloth_white', 2))), C('cloth_black', 1))
    gate = PC(key=t['key']); gm = gate.mat('wood_dark', 3, 1)
    for x in (110, 128): gate.form(gate.rect(x - 1.5, hz - 4, x + 1.5, hz + 12), gm, sigma=1)
    gate.form(gate.seg((110, hz + 1), (124, hz + 9), 2.2), gm, sigma=1); gate.form(gate.seg((110, hz + 6), (121, hz + 12), 2.2), gm, sigma=1)
    s.over(single(gate, 2))
    drystone_wall(s, -2, 136, 79, 25, t, ramp='stone', first=1, seed=6, big=True)
    calm_bottom(s, 112, 2)
    return s


def pasture_ram(fi, f, base='storm'):
    kind = form_kind(f['name']); t = T(time_for(base, kind), kind)
    s = pasture_scene(t, kind)
    s.over(ram_creature(f, t))
    img = epic_air(s.img(), kind, 18, 92, 34, 12, 12)
    return snap(img), (93, 32)


PICS = {'meadow_hopper': (meadow_hopper, HARE.HOPPER_FORMS), 'thistle_boar': (thistle_boar, BOAR.THISTLE_FORMS),
        'clover_stag': (clover_stag, DEER.CLOVER_FORMS), 'dew_slime': (dew_slime, BLOBS.DEW_FORMS),
        'bramble_hen': (bramble_hen, BIRDS.HEN_FORMS), 'burrow_fox': (burrow_fox, FOX.FORMS), 'honey_beetle': (honey_beetle, BUGS.BEETLE_FORMS),
        'pasture_ram': (pasture_ram, HEAVY.RAM_FORMS)}


if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or PICS):
        fn, forms = PICS[sid]; tall = []
        for i, f in enumerate(forms):
            im, foc = fn(i, f); tall.append(im)
        sh = crop_rows(tall); sh.save(os.path.join(PREV, '%s_rows.png' % sid))
        big = sh.resize((sh.width * 4, sh.height * 4), Image.NEAREST); big.save(os.path.join(PREV, '%s_rows4.png' % sid))
        print(sid, 'ok')
