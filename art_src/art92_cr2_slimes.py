# 0.92.0 (cr2): the Tidelands' slimes, 32 px frames: the Mire Slime (Mirefen) and the Spore Slime (Sporehollow).
# MIRE SLIME: a heap of living mud. One soft dome that spreads where it meets the ground, lumpier and lower than a clean slime, with a
#   second smaller lump slumped against its back. No limbs. Its face on its FRONT: two pale round eyes with dark pupils, set wide, and a
#   mouth between and below them. Darker wet mud low down, a wet shine on its upper front. A broken reed stands in the top of it, rooted.
# SPORE SLIME: a slime gone to mushrooms. One soft dome spreading where it meets the ground, no limbs; two eyes on its front, set wide,
#   a mouth between and below them; THREE small mushrooms grow out of its top, rooted in it, the middle one tallest; a darker core inside;
#   a few pale spores on its sides. It keeps its volume: flattened it spreads, rearing it narrows.
# Both go by hops. Frames as Creature reads them: 0-1 idle (a breath), 2-5 a hop (gather, rise, air, land), 6 wind-up (draws back and
# down), 7 strike (lunges out, mouth open), 8 hurt (flinches, eyes shut), 9 deep wind-up, 10 follow-through, 11-12 toward you, 13-14 away.
from art92_cr2_rig import *

S = 32; G = 29


def clip_floor(c, m, floor_y):
    """Cut a mask off below the floor row (base coordinates)."""
    yy = np.arange(c.h)[:, None] + 0.5
    return m & (yy < c.Y(floor_y + 1))


def dome(c, cx, base, w, h, spread=1.6):
    """A slime's body: a dome w wide (half-width) and h tall, sitting on `base`, with a skirt that spreads where it meets the ground."""
    m = c.ellipse(cx, base - h * 0.52, w, h * 0.56) | c.ellipse(cx, base - h * 0.2, w + spread, h * 0.26)
    return clip_floor(c, m, base)


def eyes(c, f, ex, ey, gap, squint=False, look=1.0, big=False):
    """Two pale round eyes set wide, each with a dark pupil low and toward where it looks; shut, a short dark line each."""
    ink = PAL.col('ink', 1)
    for d in (-gap, gap):
        x = int(math.floor(ex + d))
        if squint:
            c.put(x - 1, ey + 1, ink); c.put(x, ey + 1, ink); c.put(x + 1, ey, ink) if d > 0 else c.put(x - 2, ey, ink)
            continue
        col = PAL.col(*f['eye'])
        for (dx, dy) in ((0, 0), (1, 0), (0, 1), (1, 1)) + (((0, -1), (1, -1)) if big else ()):
            c.put(x + dx, ey + dy, col)
        px = x + (1 if look > 0.3 else 0)
        c.put(px, ey + 1, PAL.col(*f.get('pupil', ('ink', 0))))


def open_mouth(c, mx, my):
    """An open mouth, 3 x 2: a dark top row and a red tongue under it (an ellipse this small renders as a plus sign)."""
    x0 = int(math.floor(mx - 1)); y0 = int(math.floor(my))
    for dx in range(3): c.put(x0 + dx, y0, PAL.col('ink', 1))
    for dx in range(3): c.put(x0 + dx, y0 + 1, PAL.col('berry', 2) if dx == 1 else PAL.col('berry', 1))


def mire_side(f, k=1.0, sq=0.0, lift=0, lean=0.0, mouth=False, squint=False, look=1.0, back_view=False, front_view=False, reed_sway=0.0):
    """sq: squash (+ wide and low, - tall and narrow); lift: off the ground (a hop); lean: toward where it goes."""
    c = SC(S, k, 3)
    bd = c.mat(f['body'], 4, f.get('first')); wt = c.mat(f['wet'], 2, f.get('wet_first'))
    sh = c.mat(f['shine'], 1, ramp_len(f['shine']) - 2)
    w = 7.4 * (1 + 0.24 * sq); h = 11.0 * (1 - 0.26 * sq); base = G - lift
    cx = (16.8 if not (front_view or back_view) else 16.0) + lean
    m = dome(c, cx, base, w, h, 1.8 * (1 + sq * 0.5))
    if not (front_view or back_view):                        # the smaller lump slumped against its back
        lb = c.ellipse(cx - w - 0.6 - lean * 0.4, base - h * 0.28, 3.6 * (1 + 0.2 * sq), h * 0.36)
        m |= clip_floor(c, lb, base)
    else:                                                     # seen from the front or behind, the lump shows at one side
        lb = c.ellipse(cx - w * 0.85, base - h * 0.24, 3.2, h * 0.3)
        m |= clip_floor(c, lb, base)
    c.sphere(m, bd, cx - w * 0.35, base - h * 0.86, w * 1.3, h * 1.0, amb=0.16)
    # wet mud low down: a darker band along the foot with a few lobes rising into the body
    low = (c.ellipse(cx - 1.0, base + 0.4, w + 3.0, h * 0.22) | c.ellipse(cx + w * 0.55, base - h * 0.16, 1.8, h * 0.22) | c.ellipse(cx - w * 0.5, base - h * 0.12, 1.6, h * 0.2)) & m
    c.sphere(low, wt, cx - w * 0.4, base - h * 0.5, w * 1.3, h * 0.8, amb=0.2)
    if f.get('stripes'):                                      # Wildmark: dark stripes over the crown
        st_ = c.mat(f['stripes'], 1, f.get('stripe_first', 1))
        for dx_ in (-3.6, -0.6, 2.6):
            sm = c.poly([(cx + dx_, base - h + 0.6), (cx + dx_ + 1.5, base - h + 0.9), (cx + dx_ + 0.2, base - h * 0.42), (cx + dx_ - 1.2, base - h * 0.46)]) & m & ~low
            c.fill(sm, st_, 0.5)
    # the wet shine: a short glint on the crown where the light falls, placed by hand (a splash of white read as a stain)
    gx = cx - w * (0.5 if back_view else 0.38); gy = base - h * 0.8
    for (dx_, dy_) in ((0, 0), (1, 0), (-1, 1)): c.put(gx + dx_, gy + dy_, PAL.col(f['shine'], f.get('shine_step', -2)))
    if f.get('crystals'):
        cr = c.mat(f['crystals'], 2)
        for (dx_, hh) in ((-3.4, 3.0), (-0.6, 4.0), (2.2, 2.6)):
            c.face(c.poly([(cx + dx_ - 1.3, base - h + 1.6), (cx + dx_ + 0.1, base - h - hh + 0.6), (cx + dx_ + 1.4, base - h + 1.6)]), cr, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2)
        hx = cx + (1.0 if not (front_view or back_view) else 0.0)
        c.face(c.poly([(hx - 1.4, base - h + 1.2), (hx - 0.2, base - h - 2.6), (hx + 1.4, base - h + 1.2)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    if not back_view:
        ex = cx + (2.4 * look if not front_view else 0.0); ey = int(round(c.Y(base - h * 0.58) / c.k)) if k == 1.0 else base - h * 0.58
        ey = int(math.floor(base - h * 0.6))
        eyes(c, f, ex - 0.5, ey, 2.6 if not front_view else 3.0, squint, look if not front_view else 0.0)
        mx = ex + (0.4 if not front_view else 0.0); my = ey + 3
        open_mouth(c, mx, my) if mouth else (c.put(mx - 0.5, my, PAL.col('ink', 1)), c.put(mx + 0.5, my, PAL.col('ink', 1)))
    img = finish(c)
    # the broken reed: a thin stalk rooted in its top, bent over where it snapped (its own dark line, not outlined again)
    rx = cx + (0.6 if not (front_view or back_view) else 0.4) - 0.8 * lean * 0.5; ry = base - h + 1.0
    top = (rx - 0.4 + reed_sway, ry - 7.5); bend = (top[0] + 2.4 - reed_sway * 0.5, top[1] + 2.4)
    rc = PAL.ramp(f['reed']); a = np.array(img)
    for (x0, y0, x1, y1, col) in ((rx, ry, top[0], top[1], rc[1]), (top[0], top[1], bend[0], bend[1], rc[2])):
        for (x, y) in line_pts(c.X(x0), c.Y(y0), c.X(x1), c.Y(y1)):
            if 0 <= x < c.w and 0 <= y < c.h and a[y, x, 3] == 0: a[y, x, :3] = col; a[y, x, 3] = 255
    return Image.fromarray(a, 'RGBA')


def mire_frames(f, k=1.0):
    M = lambda **kw: mire_side(f, k, **kw)
    return [M(sq=0.0), M(sq=0.14, reed_sway=0.6),
            M(sq=0.42), M(sq=-0.30, lift=1, lean=0.8), M(sq=-0.12, lift=3, lean=1.2, reed_sway=-0.6), M(sq=0.5, lean=0.6, reed_sway=0.6),
            M(sq=0.55, lean=-1.0), M(sq=-0.40, lean=2.2, mouth=True, lift=1, reed_sway=-1.0), M(sq=0.28, lean=-1.4, squint=True, reed_sway=1.0),
            M(sq=0.8, lean=-1.6), M(sq=-0.08, lean=1.0, reed_sway=-0.6),
            M(sq=0.0, front_view=True), M(sq=0.22, front_view=True, reed_sway=0.6), M(sq=0.0, back_view=True), M(sq=0.22, back_view=True, reed_sway=0.6)]


MIRE_FORMS = [
    {'name': 'common', 'body': 'mud', 'first': 3, 'wet': 'soil', 'wet_first': 3, 'shine': 'salt', 'reed': 'reed', 'eye': ('salt', 3)},
    {'name': 'Wildmark', 'body': 'leaf_dark', 'first': 2, 'wet': 'grass_forest', 'wet_first': 1, 'shine': 'leaf_teal', 'reed': 'reed', 'eye': ('salt', 3), 'stripes': 'grass_forest', 'stripe_first': 1},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'wet': 'cloth_navy', 'wet_first': 1, 'shine': 'petal_violet', 'reed': 'petal_violet', 'eye': ('petal_yellow', 2)},
    {'name': 'Frost', 'body': 'mithril', 'first': 1, 'wet': 'slate', 'wet_first': 2, 'shine': 'foam', 'reed': 'ice', 'eye': ('foam', 2), 'pupil': ('cloth_navy', 0), 'crystals': 'crystal_blue'},
    {'name': 'Gilded', 'body': 'gold', 'first': 1, 'wet': 'brass', 'wet_first': 2, 'shine': 'foam', 'reed': 'salt', 'eye': ('salt', 3), 'horns': 'marble'},
]


# ------------------------------------------------------------------ spore slime
def shroom(c, sx, yb, ht, cr_, st, cp, gl, tilt=0.0):
    """A small mushroom rooted at (sx, yb): a stem ht tall and a domed cap cr_ wide (half-width), its gills a dark line under the rim."""
    sw = 0.7 if cr_ < 2.2 else 1.1
    c.fill(c.rect(sx - sw, yb - ht, sx + sw, yb + 1.5), st, 0.62)
    cy = yb - ht; tx = sx + tilt
    capm = c.ellipse(tx, cy, cr_, cr_ * 0.9) & c.rect(tx - cr_ - 1, cy - cr_ - 1, tx + cr_ + 1, cy + 0.5)
    c.sphere(capm, cp, tx - cr_ * 0.45, cy - cr_ * 0.7, cr_ * 1.2, cr_ * 1.0, amb=0.25)
    c.fill(c.rect(tx - cr_ + 0.6, cy, tx + cr_ - 0.4, cy + 1.0), gl, 0.3)                 # the gills: a dark line under the cap


def spore_side(f, k=1.0, sq=0.0, lift=0, lean=0.0, mouth=False, squint=False, look=1.0, back_view=False, front_view=False, nod=0.0):
    """Two layers: the body, then its three mushrooms standing on its crown (an inner line where they meet it). The caps stand clear of
    each other and above the eyes, so at 1x they read as three mushrooms and not as a second face."""
    w = 7.4 * (1 + 0.22 * sq); h = 10.4 * (1 - 0.24 * sq); base = G - lift
    side = not (front_view or back_view)
    cx = (16.0 if not side else 15.4) + lean; crown = base - h * 1.07
    layers = []
    c = SC(S, k, 4)
    bd = c.mat(f['body'], 4, f.get('first')); cr = c.mat(f['core'], 2, f.get('core_first'))
    m = dome(c, cx, base, w, h, 1.6 * (1 + sq * 0.5))
    c.sphere(m, bd, cx - w * 0.35, base - h * 0.85, w * 1.25, h * 0.98, amb=0.16)
    corex = cx - (2.4 if side else 0.0) - lean * 0.3                                   # the darker core, low and to the back, under the skin
    c.sphere(c.ellipse(corex, base - h * 0.2, w * 0.34, h * 0.14) & m, cr, corex - 1.0, base - h * 0.32, w * 0.6, h * 0.3, amb=0.45)
    if f.get('stripes'):
        st_ = c.mat(f['stripes'], 1, f.get('stripe_first', 1))
        for dx_ in ((-4.6, -1.8) if side else (-4.8, 4.0)):
            c.fill(c.poly([(cx + dx_, base - h * 0.86), (cx + dx_ + 1.4, base - h * 0.82), (cx + dx_ + 0.6, base - h * 0.46), (cx + dx_ - 0.8, base - h * 0.5)]) & m, st_, 0.5)
    gx = cx - w * (0.5 if back_view else 0.46); gy = base - h * 0.7
    for (dx_, dy_) in ((0, 0), (1, 0), (-1, 1)): c.put(gx + dx_, gy + dy_, PAL.col(f['shine'], f.get('shine_step', -2)))
    for (dx_, dy_) in (((-5.6, 0.36), (-3.6, 0.16)) if side else ((-5.4, 0.36), (5.2, 0.3))):      # pale spores on its flanks: two placed dots
        c.put(cx + dx_, base - h * dy_, PAL.col(*f['spore']))
    if f.get('crystals'):
        crm = c.mat(f['crystals'], 2)
        for (dx_, hh) in ((-5.2, 2.6), (5.2, 2.4)):
            c.face(c.poly([(cx + dx_ - 1.2, base - h * 0.6), (cx + dx_ * 1.08, base - h * 0.6 - hh), (cx + dx_ + 1.2, base - h * 0.6)]), crm, (-0.5, -0.7, 0.5), amb=0.4)
    if not back_view:
        ex = cx + (2.4 * look if side else 0.0); ey = int(math.floor(base - h * 0.6))
        eyes(c, f, ex - 0.5, ey, 2.6 if side else 3.0, squint, look if side else 0.0)
        mx = ex + (0.4 if side else 0.0); my = ey + 3
        open_mouth(c, mx, my) if mouth else (c.put(mx - 0.5, my, PAL.col('ink', 1)), c.put(mx + 0.5, my, PAL.col('ink', 1)))
    layers.append(flat(c))
    # the three mushrooms on its crown, the middle one tallest; their caps clear of one another
    c2 = SC(S, k, 5)
    stm = c2.mat(f['stem'], 2, ramp_len(f['stem']) - 3); cp = c2.mat(f['cap'], 3, f.get('cap_first')); gl = c2.mat(f['gill'], 1, f.get('gill_first', 1))
    if f.get('horns'): hn = c2.mat(f['horns'], 2)
    spots = ((-4.6, 1.6, 2.2, 1.9), (0.3, 1.0, 4.8, 2.7), (4.8, 1.8, 2.0, 1.8))      # dx, how far down the crown it roots, stem height, cap half-width
    for i, (dx_, down, ht, cr_) in enumerate(spots):
        sx = cx + dx_ * (1 + 0.1 * sq) + nod * (0.5 if i == 1 else 0.3)
        yb = crown + down + abs(dx_) * 0.35
        sw = 0.6 if cr_ < 2.2 else 1.0
        c2.fill(c2.rect(sx - sw, yb - ht, sx + sw, yb + 1.2), stm, 0.62)
        cy = yb - ht; tx = sx + nod * 0.4
        capm = c2.ellipse(tx, cy + 0.2, cr_, cr_ * 0.95) & c2.rect(tx - cr_ - 1, cy - cr_ - 1, tx + cr_ + 1, cy + 0.6)
        c2.sphere(capm, cp, tx - cr_ * 0.45, cy - cr_ * 0.7, cr_ * 1.2, cr_ * 1.0, amb=0.25)
        c2.fill(c2.rect(tx - cr_ + 0.7, cy, tx + cr_ - 0.5, cy + 0.9), gl, 0.3)                 # the gills: a dark line under the cap
    if f.get('horns'):                                              # Gilded: a short pale horn on the brow, in front of the crown
        hx = cx + (2.0 if side else 0.0)
        c2.face(c2.poly([(hx - 1.1, crown + 2.6), (hx + (0.6 if side else 0.0), crown - 0.6), (hx + 1.1, crown + 2.6)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    layers.append(flat(c2))
    return compose(layers)


def spore_frames(f, k=1.0):
    M = lambda **kw: spore_side(f, k, **kw)
    return [M(sq=0.0), M(sq=0.14, nod=0.8),
            M(sq=0.42, nod=0.6), M(sq=-0.30, lift=1, lean=0.8, nod=-0.6), M(sq=-0.12, lift=3, lean=1.2, nod=-1.0), M(sq=0.5, lean=0.6, nod=1.0),
            M(sq=0.55, lean=-1.0, nod=1.0), M(sq=-0.40, lean=2.2, mouth=True, lift=1, nod=-1.2), M(sq=0.28, lean=-1.4, squint=True, nod=1.4),
            M(sq=0.8, lean=-1.6, nod=1.4), M(sq=-0.08, lean=1.0, nod=-0.6),
            M(sq=0.0, front_view=True), M(sq=0.22, front_view=True, nod=0.6), M(sq=0.0, back_view=True), M(sq=0.22, back_view=True, nod=0.6)]


SPORE_FORMS = [
    {'name': 'common', 'body': 'petal_violet', 'first': 1, 'core': 'cloth_purple', 'core_first': 1, 'shine': 'magic_violet', 'cap': 'magic_teal', 'cap_first': 1, 'gill': 'cloth_teal', 'stem': 'fur_cream', 'spore': ('petal_white', 3), 'eye': ('salt', 3)},
    {'name': 'Wildmark', 'body': 'cloth_pink', 'first': 1, 'core': 'leaf_blossom', 'core_first': 0, 'shine': 'magic_pink', 'cap': 'cloth_blue', 'cap_first': 1, 'gill': 'cloth_navy', 'stem': 'fur_cream', 'spore': ('petal_white', 3), 'eye': ('salt', 3), 'stripes': 'leaf_blossom', 'stripe_first': 1},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'core': 'cloth_navy', 'core_first': 0, 'shine': 'petal_violet', 'cap': 'berry', 'cap_first': 1, 'gill': 'cloth_red', 'gill_first': 0, 'stem': 'ui_slate', 'spore': ('magic_pink', 3), 'eye': ('petal_yellow', 2)},
    {'name': 'Frost', 'body': 'ice', 'first': 0, 'core': 'water', 'core_first': 4, 'shine': 'foam', 'cap': 'crystal_blue', 'cap_first': 1, 'gill': 'water', 'gill_first': 2, 'stem': 'snow', 'spore': ('foam', 2), 'eye': ('foam', 2), 'pupil': ('cloth_navy', 0), 'crystals': 'crystal_blue'},
    {'name': 'Gilded', 'body': 'gold', 'first': 1, 'core': 'brass', 'core_first': 1, 'shine': 'foam', 'cap': 'salt', 'cap_first': 1, 'gill': 'brass', 'gill_first': 1, 'stem': 'petal_yellow', 'spore': ('foam', 2), 'eye': ('salt', 3), 'horns': 'marble'},
]

SPECIES = {'mire_slime': (MIRE_FORMS, mire_frames), 'spore_slime': (SPORE_FORMS, spore_frames)}


def rows(sid, k=1.0):
    forms, fn = SPECIES[sid]; return [fn(f, k) for f in forms]


if __name__ == '__main__':
    import sys
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    for sid in (args or SPECIES):
        rs = rows(sid)
        if '--peek' in sys.argv: print(peek(sid, rs)); continue
        install(sid, rs)
