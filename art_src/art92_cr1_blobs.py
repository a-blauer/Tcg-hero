# 0.92.0 (cr1): the Greenlands' blobs: the Dew Slime (Greenmeadow, 32 px), the Gourd Fiend (the vale's enemy pumpkin, 48 px) and the
# Slime King (Greenmeadow's boss, 96 px).
# DEW SLIME: one soft dome spreading into a skirt where it meets the ground, and nothing else; its face on its front, turned the way it
#   goes: two large dark eyes set wide, a small mouth between and below; a darker core seen through it; a wet shine on its upper front. It
#   keeps its volume: flattened it spreads, rearing it narrows. It goes by hops.
# SLIME KING: the same, as big as a room: a vast dome, wider than tall, that bulges into fat lobes at the floor; two large heavy-lidded
#   eyes and a very wide, pleased mouth; a darker core low inside and a few big slow bubbles; on top, sunk a little into the slime and
#   tipped to one side, a gold CROWN (a band, five points, a jewel on each point and a row round the band); smaller blobs of itself
#   joined at its sides. Its wind-up is a deep squash before it slams; the telegraph reads from across the room.
# GOURD FIEND: one great ribbed pumpkin, wider than tall, on a mat of short vine roots it bounces on; a carved face lit from inside (two
#   slanted triangle eyes, a triangle nose, a jagged grin); a thick bent stem on top, and from beside it two vine tendrils, each curling at
#   its tip and carrying one broad leaf.
from art92_cr1_rig import *


def clip_floor(c, m, floor_y):
    """Cut a mask off below the floor row (base coordinates)."""
    yy = np.arange(c.h)[:, None] + 0.5
    return m & (yy < c.Y(floor_y + 1))


# ------------------------------------------------------------------ dew slime
def slime_side(f, k=1.0, sq=0.0, lift=0, lean=0.0, mouth=False, squint=False, look=1.0):
    """sq: squash (+ wide and low, - tall and narrow); lift: off the ground (a hop); lean: toward where it goes."""
    S = 32; G = 29; c = SC(S, k, 3)
    bd = c.mat(f['body'], 3, f.get('first')); cr = c.mat(f['core'], 2, f.get('core_first')); sh = c.mat(f['shine'], 1, ramp_len(f['shine']) - 2)
    w = 8.6 * (1 + 0.22 * sq); h = 13.0 * (1 - 0.24 * sq); cx = 16.0 + lean; base = G - lift
    m = c.ellipse(cx, base - h * 0.52, w, h * 0.56) | c.ellipse(cx, base - h * 0.2, w + 1.6 * (1 + sq), h * 0.26)
    m = clip_floor(c, m, base)
    c.sphere(m, bd, cx - w * 0.3, base - h * 0.8, w * 1.2, h * 0.95, amb=0.2)
    c.sphere(c.ellipse(cx - 1.2 - lean * 0.3, base - h * 0.32, w * 0.42, h * 0.24) & m, cr, cx - 2, base - h * 0.4, w * 0.5, h * 0.3, amb=0.35)       # the darker core
    c.fill(c.ellipse(cx - w * 0.42, base - h * 0.72, 1.4, 1.0) & m, sh, 0.9)                                                                    # the wet shine
    c.fill(c.ellipse(cx - w * 0.18, base - h * 0.88, 0.9, 0.6) & m, sh, 0.9)
    ex = cx + 1.6 * look; ey = base - h * 0.5
    for i, d in enumerate((-2.0, 2.4)):                                    # two big dark eyes, set wide, turned the way it goes
        x = ex + d
        if squint:
            c.put(x - 0.5, ey + 0.6, PAL.col('ink', 1)); c.put(x + 0.5, ey + 0.6, PAL.col('ink', 1))
        else:
            c.fill(c.ellipse(x, ey, 0.9, 1.4), c.mat('ink', 1, 1), 0.5); c.put(x - 0.4, ey - 0.8, PAL.col(f['shine'], -1))
    if mouth: c.fill(c.ellipse(ex + 0.3, ey + 2.6, 1.4, 1.0), c.mat('berry', 1, 1), 0.3)
    else: c.put(ex + 0.2, ey + 2.4, PAL.col('ink', 2)); c.put(ex + 0.8, ey + 2.4, PAL.col('ink', 2))
    for dec in ('moss', 'crystals', 'spikes', 'fins'):
        if f.get(dec):
            dm = c.mat(f[dec], 2)
            if dec == 'moss':
                for dx_ in (-2.6, 0.4, 3.0): c.sphere(c.ellipse(cx + dx_, base - h + 0.8, 1.7, 1.1), dm, cx + dx_ - 0.5, base - h + 0.3, 2, 1.4, amb=0.3)
            else:
                for dx_ in (-2.6, 0.4, 3.0): c.face(c.poly([(cx + dx_ - 1.1, base - h + 1.4), (cx + dx_, base - h - 1.6), (cx + dx_ + 1.2, base - h + 1.4)]), dm, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2); c.face(c.poly([(cx - 0.8, base - h + 1.0), (cx + 0.4, base - h - 2.4), (cx + 1.2, base - h + 1.2)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    if f.get('stripes'):
        st_ = c.mat(f['stripes'], 1, 1)
        for dx_ in (-4.4, -1.6, 1.4): c.fill(c.poly([(cx + dx_, base - h + 0.8), (cx + dx_ + 1.2, base - h + 0.8), (cx + dx_ - 0.6, base - h * 0.45), (cx + dx_ - 1.4, base - h * 0.48)]) & m, st_, 0.4)
    return finish(c)


def slime_frames(f, P, k=1.0):
    S_ = lambda **kw: slime_side(f, k, **kw)
    return [S_(sq=0.0), S_(sq=0.18),
            S_(sq=0.45), S_(sq=-0.35, lift=1, lean=0.8), S_(sq=-0.15, lift=3, lean=1.2), S_(sq=0.55, lean=0.6),       # a hop: squash, rise, fly, land
            S_(sq=0.6, lean=-1.0), S_(sq=-0.45, lean=2.0, mouth=True, lift=1), S_(sq=0.3, lean=-1.4, squint=True),
            S_(sq=0.85, lean=-1.6), S_(sq=-0.1, lean=1.0),
            S_(sq=0.0, look=0.0), S_(sq=0.25, look=0.0), slime_back(f, k, 0.0), slime_back(f, k, 0.25)]


def slime_back(f, k=1.0, sq=0.0):
    S = 32; G = 29; c = SC(S, k, 5); bd = c.mat(f['body'], 3, f.get('first')); cr = c.mat(f['core'], 2, f.get('core_first')); sh = c.mat(f['shine'], 1, ramp_len(f['shine']) - 2)
    w = 8.6 * (1 + 0.22 * sq); h = 13.0 * (1 - 0.24 * sq); cx = 16.0
    m = clip_floor(c, c.ellipse(cx, G - h * 0.52, w, h * 0.56) | c.ellipse(cx, G - h * 0.2, w + 1.6, h * 0.26), G)
    c.sphere(m, bd, cx - w * 0.3, G - h * 0.8, w * 1.2, h * 0.95, amb=0.2)
    c.sphere(c.ellipse(cx - 1.0, G - h * 0.3, w * 0.4, h * 0.22) & m, cr, cx - 2, G - h * 0.4, w * 0.5, h * 0.3, amb=0.35)
    c.fill(c.ellipse(cx - w * 0.42, G - h * 0.72, 1.4, 1.0) & m, sh, 0.9)
    for dec in ('moss', 'crystals', 'spikes', 'fins'):
        if f.get(dec):
            dm = c.mat(f[dec], 2)
            for dx_ in (-2.6, 0.4, 3.0):
                if dec == 'moss': c.sphere(c.ellipse(cx + dx_, G - h + 0.8, 1.7, 1.1), dm, cx + dx_ - 0.5, G - h + 0.3, 2, 1.4, amb=0.3)
                else: c.face(c.poly([(cx + dx_ - 1.1, G - h + 1.4), (cx + dx_, G - h - 1.6), (cx + dx_ + 1.2, G - h + 1.4)]), dm, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('horns'):
        hn = c.mat(f['horns'], 2); c.face(c.poly([(cx - 0.8, G - h + 1.0), (cx + 0.4, G - h - 2.4), (cx + 1.2, G - h + 1.2)]), hn, (-0.5, -0.5, 0.7), amb=0.5)
    return finish(c)


# ------------------------------------------------------------------ slime king
def king_side(f, k=1.0, sq=0.0, lift=0, lean=0.0, mouth=0.0, squint=False, look=1.0, back_view=False, crown_tip=0.0):
    S = 96; G = 93; c = SC(S, k, 3)
    bd = c.mat(f['body'], 4, f.get('first')); cr = c.mat(f['core'], 2, f.get('core_first')); sh = c.mat(f['shine'], 2, ramp_len(f['shine']) - 3)
    gd = c.mat(f['crown'], 3, f.get('crown_first')); jw = c.mat(f['jewel'], 2, f.get('jewel_first'))
    w = 30.0 * (1 + 0.16 * sq); h = 44.0 * (1 - 0.2 * sq); cx = 48.0 + lean; base = G - lift
    m = c.ellipse(cx, base - h * 0.5, w, h * 0.54) | c.ellipse(cx, base - h * 0.17, w + 7.0 * (1 + sq * 0.6), h * 0.22)
    for (dx_, r_) in ((-w - 3.0, 6.0), (w + 3.0, 5.6)):                    # smaller blobs of itself, joined at the sides
        m |= c.ellipse(cx + dx_, base - r_ * 0.8, r_, r_ * 0.85)
    m = clip_floor(c, m, base)
    c.sphere(m, bd, cx - w * 0.35, base - h * 0.8, w * 1.25, h * 0.98, amb=0.2)
    c.sphere(c.ellipse(cx - 3 - lean * 0.2, base - h * 0.26, w * 0.45, h * 0.2) & m, cr, cx - 6, base - h * 0.34, w * 0.55, h * 0.26, amb=0.35)
    for (dx_, dy_, r_) in ((-14, 0.36, 3.0), (13, 0.30, 2.4), (19, 0.58, 1.8)):                   # big slow bubbles under the skin: a lighter ring
        bm = c.ellipse(cx + dx_, base - h * dy_, r_, r_) & ~c.ellipse(cx + dx_ + 0.6, base - h * dy_ + 0.6, r_ - 1.0, r_ - 1.0) & m
        c.add(bm, 0.22)
    c.fill(c.ellipse(cx - w * 0.5, base - h * 0.74, 3.6, 2.2) & m, sh, 0.95)
    c.fill(c.ellipse(cx - w * 0.3, base - h * 0.86, 2.0, 1.2) & m, sh, 0.95)
    if not back_view:
        ex = cx + 6.0 * look; ey = base - h * 0.52
        for d in (-9.0, 9.0):
            x = ex + d
            if squint:
                c.fill(c.rect(x - 3.4, ey - 0.6, x + 3.4, ey + 1.4), c.mat('ink', 1, 1), 0.5)
            else:
                c.fill(c.ellipse(x, ey, 3.0, 3.6), c.mat('ink', 1, 1), 0.5)
                c.put(x - 1.4, ey - 2.0, PAL.col(f['shine'], -1)); c.put(x - 0.6, ey - 2.0, PAL.col(f['shine'], -1))
                c.fill(c.ellipse(x, ey - 2.6, 3.6, 1.6) & ~c.ellipse(x, ey + 0.4, 3.4, 3.4), bd, 0.32)            # heavy lids
        mw = 12.0 + 4 * mouth; my = ey + 9.0
        mm = c.ellipse(ex, my, mw, 1.4 + 4.0 * mouth) & ~c.ellipse(ex, my - 2.0 - 2.0 * mouth, mw * 1.05, 1.6 + 2.6 * mouth)
        c.fill(mm, c.mat('ink', 1, 2) if mouth < 0.3 else c.mat('berry', 2, 1), 0.4)                          # a very wide, pleased mouth
    # the crown, sunk in at the top and tipped
    ctop = base - h + 3.6; tip = crown_tip; CW = 12.0
    band = c.poly([(cx - CW, ctop + 2.6 + tip), (cx + CW, ctop + 2.6 - tip), (cx + CW + 0.4, ctop - 3.4 - tip), (cx - CW + 0.4, ctop - 3.4 + tip)])
    c.face(band, gd, (-0.3, -0.5, 0.8), amb=0.35)
    for i in range(5):
        px_ = cx - CW + 2.0 + i * (CW * 2 - 4.0) / 4.0; py_ = ctop - 3.4 - tip * (px_ - cx) / CW
        ht = 7.6 + (1.6 if i == 2 else 0)
        pt = c.poly([(px_ - 2.2, py_ + 0.4), (px_, py_ - ht), (px_ + 2.2, py_ + 0.4)]); c.face(pt, gd, (-0.4, -0.6, 0.6), amb=0.35)
        c.sphere(c.ellipse(px_, py_ - ht - 0.4, 1.5, 1.5), jw, px_ - 0.5, py_ - ht - 0.9, 1.8, 1.8, amb=0.45)
    for i in range(4):
        px_ = cx - CW + 4.8 + i * (CW * 2 - 9.6) / 3.0; c.sphere(c.ellipse(px_, ctop - 0.4 - tip * (px_ - cx) / CW, 1.3, 1.3), jw, px_ - 0.4, ctop - 0.9, 1.6, 1.6, amb=0.45)
    for dec in ('crystals', 'spikes', 'fins', 'moss'):
        if f.get(dec):
            dm = c.mat(f[dec], 2)
            for dx_ in (-18, -12, 12, 18):
                yy = base - h * 0.84 + abs(dx_) * 0.55
                if dec == 'moss': c.sphere(c.ellipse(cx + dx_, yy, 3.0, 1.8), dm, cx + dx_ - 1, yy - 0.8, 3.4, 2.2, amb=0.3)
                else: c.face(c.poly([(cx + dx_ - 2.0, yy + 1.0), (cx + dx_ + (1.0 if dec == 'fins' else 0), yy - 5.0), (cx + dx_ + 2.0, yy + 1.0)]), dm, (-0.5, -0.7, 0.5), amb=0.4)
    if f.get('spots'):
        sp_ = c.mat(f['spots'], 2, 1)
        for (dx_, dy_, r_) in ((-16, 0.55, 2.6), (-8, 0.70, 2.0), (16, 0.48, 2.2), (6, 0.30, 1.8), (-20, 0.30, 1.8)):
            c.fill(c.ellipse(cx + dx_, base - h * dy_, r_, r_ * 0.8) & m, sp_, 0.4)
    return finish(c, min_patch=4)


def king_frames(f, P, k=1.0):
    S_ = lambda **kw: king_side(f, k, **kw)
    return [S_(), S_(sq=0.08, crown_tip=0.4),
            S_(sq=0.3), S_(sq=-0.2, lift=2, lean=2, crown_tip=-0.4), S_(sq=-0.1, lift=4, lean=3), S_(sq=0.36, lean=1, crown_tip=0.6),
            S_(sq=0.5, lean=-2, crown_tip=0.8), S_(sq=-0.3, lean=4, mouth=1.0, lift=2, crown_tip=-0.8), S_(sq=0.25, lean=-3, squint=True, crown_tip=1.2),
            S_(sq=0.75, lean=-3, crown_tip=1.0), S_(sq=0.1, lean=2, mouth=0.4),
            S_(look=0.0), S_(sq=0.12, look=0.0), S_(back_view=True), S_(sq=0.12, back_view=True)]


# ------------------------------------------------------------------ gourd fiend
def gourd_side(f, k=1.0, sq=0.0, lift=0, lean=0.0, grin=0.0, squint=False, look=1.0, back_view=False, tend=0.0):
    S = 48; G = 45; c = SC(S, k, 3)
    pm = c.mat(f['body'], 3, f.get('first')); rb = c.mat(f['rib'], 2, f.get('rib_first')); vn = c.mat(f['vine'], 2, f.get('vine_first'))
    lf = c.mat(f['leaf'], 2, f.get('leaf_first')); gl = c.mat(f['glow'], 2, f.get('glow_first'))
    w = 11.6 * (1 + 0.14 * sq); h = 16.0 * (1 - 0.16 * sq); cx = 24.0 + lean; base = G - 1.6 - lift
    # the mat of short vine roots under it
    for d in (-6, -3, 0, 3, 6):
        c.thin_line([(cx + d, base - 0.6), (cx + d * 1.35 + (1 if d >= 0 else -1), G - (0 if lift == 0 else 0) + min(0, -lift + 1.6))], PAL.col(f['vine'], 1))
    body = c.ellipse(cx, base - h / 2.0, w, h / 2.0)
    c.sphere(body, pm, cx - w * 0.3, base - h * 0.72, w * 1.1, h * 0.62, amb=0.2)
    for d in (-0.62, -0.28, 0.06, 0.40, 0.72):                              # deep ribs from stem to base
        rx_ = cx + d * w * (0.8 if not back_view else 0.8); c.fill(c.ellipse(rx_, base - h / 2.0, 0.7, h / 2.0 - 1.2) & body, rb, 0.32)
    top = base - h
    stem = [(cx - 0.4, top + 1.6), (cx + 0.4, top - 2.2), (cx + 2.6, top - 3.6)]
    limb(c, stem, [2.6, 2.2, 1.6], vn, shade='flat', lit=0.5)
    for sgn in (-1, 1):                                                     # two vine tendrils, a broad leaf on each, curling at the tip
        a0 = (cx + sgn * 2.4, top + 1.0); a1 = (cx + sgn * (8.0 + tend * 2), top - 3.0 - tend * 3); a2 = (cx + sgn * (11.0 + tend * 3), top + 0.6 - tend * 4)
        c.thin_line([a0, a1, a2, (a2[0] - sgn * 1.4, a2[1] + 1.6)], PAL.col(f['vine'], 2))
        lx, ly = a1[0] - sgn * 0.6, a1[1] + 0.6
        c.sphere(c.poly([(lx, ly), (lx + sgn * 3.6, ly - 2.4), (lx + sgn * 4.4, ly + 0.8), (lx + sgn * 1.2, ly + 2.4)]), lf, lx + sgn * 1.5, ly - 1, 3, 2.4, amb=0.3)
    if not back_view:
        fx = cx + 3.0 * look; fy = base - h * 0.52
        for d in (-3.6, 3.6):                                               # slanted triangle eyes, lit from inside
            x = fx + d
            if squint: c.fill(c.poly([(x - 2.0, fy - 0.4), (x + 2.0, fy - 0.4), (x + 2.0, fy + 0.8), (x - 2.0, fy + 0.8)]), gl, 0.8)
            else: c.fill(c.poly([(x - 2.2, fy + 1.0), (x + (1.2 if d < 0 else -1.2) * 1.0, fy - 2.4), (x + 2.2, fy + 1.0)]), gl, 0.8)
        c.fill(c.poly([(fx - 1.0, fy + 2.6), (fx, fy + 1.2), (fx + 1.0, fy + 2.6)]), gl, 0.75)
        gw = 6.2 + grin * 1.2; gy = fy + 4.6                               # the jagged grin: a wide crescent with two square teeth
        mouth_m = c.poly([(fx - gw, gy - 1.0), (fx + gw, gy - 1.0), (fx + gw * 0.72, gy + 2.6 + grin * 1.4), (fx - gw * 0.72, gy + 2.6 + grin * 1.4)])
        c.fill(mouth_m & body, gl, 0.8)
        for tx_ in (fx - 2.6, fx + 1.4): c.fill(c.rect(tx_, gy - 1.2, tx_ + 2.0, gy + 0.8) & body, pm, 0.62)
    for dec in ('crystals', 'spikes'):
        if f.get(dec):
            dm = c.mat(f[dec], 2)
            for dx_ in (-6, 6): c.face(c.poly([(cx + dx_ - 1.4, top + 2.8), (cx + dx_, top - 1.6), (cx + dx_ + 1.5, top + 2.8)]), dm, (-0.5, -0.7, 0.5), amb=0.4)
    return finish(c)


def gourd_frames(f, P, k=1.0):
    S_ = lambda **kw: gourd_side(f, k, **kw)
    return [S_(), S_(sq=0.1, tend=0.3),
            S_(sq=0.35), S_(sq=-0.25, lift=2, lean=1, tend=0.5), S_(sq=-0.1, lift=4, lean=2, tend=0.8), S_(sq=0.4, lean=1, tend=0.2),
            S_(sq=0.5, lean=-2, grin=0.6, tend=1.0), S_(sq=-0.35, lift=3, lean=3, grin=1.0, tend=0.6), S_(sq=0.3, lean=-2, squint=True, tend=1.2),
            S_(sq=0.7, lean=-2, grin=0.8, tend=1.2), S_(sq=0.05, lean=1, grin=0.4),
            S_(look=0.0), S_(sq=0.12, look=0.0, tend=0.3), S_(back_view=True), S_(sq=0.12, back_view=True, tend=0.3)]


DEW_FORMS = [
    {'name': 'common', 'body': 'water_teal', 'first': 4, 'core': 'water_teal', 'core_first': 2, 'shine': 'foam'},
    {'name': 'Wildmark', 'body': 'water', 'first': 4, 'core': 'water', 'core_first': 2, 'shine': 'foam', 'stripes': 'water'},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'core': 'cloth_purple', 'core_first': 1, 'shine': 'petal_yellow'},
    {'name': 'Bloom', 'body': 'cloth_pink', 'first': 1, 'core': 'leaf_blossom', 'core_first': 1, 'shine': 'petal_white', 'moss': 'leaf'},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'core': 'brass', 'core_first': 2, 'shine': 'salt', 'horns': 'marble'},
]
KING_FORMS = [
    {'name': 'common', 'body': 'water_teal', 'first': 3, 'core': 'water_teal', 'core_first': 1, 'shine': 'foam', 'crown': 'gold', 'crown_first': 2, 'jewel': 'cloth_red', 'jewel_first': 2},
    {'name': 'Wildmark', 'body': 'water', 'first': 3, 'core': 'water', 'core_first': 1, 'shine': 'foam', 'crown': 'leaf', 'crown_first': 2, 'jewel': 'cloth_red', 'jewel_first': 2, 'spots': 'water'},
    {'name': 'Dusk', 'body': 'obsidian', 'first': 1, 'core': 'cloth_purple', 'core_first': 1, 'shine': 'petal_white', 'crown': 'petal_blue', 'crown_first': 1, 'jewel': 'petal_yellow', 'jewel_first': 2},
    {'name': 'Frost', 'body': 'ice', 'first': 1, 'core': 'water', 'core_first': 4, 'shine': 'foam', 'crown': 'salt', 'crown_first': 1, 'jewel': 'crystal_blue', 'jewel_first': 2, 'crystals': 'crystal_blue'},
    {'name': 'Gilded', 'body': 'gold', 'first': 2, 'core': 'brass', 'core_first': 2, 'shine': 'salt', 'crown': 'salt', 'crown_first': 1, 'jewel': 'magic_teal', 'jewel_first': 2},
]
GOURD_FORMS = [{'name': 'enemy', 'body': 'cloth_orange', 'first': 1, 'rib': 'leaf_autumn', 'rib_first': 1, 'vine': 'leaf_dark', 'vine_first': 2, 'leaf': 'leaf', 'leaf_first': 2, 'glow': 'fire', 'glow_first': 3}]

SPECIES = {'dew_slime': (None, DEW_FORMS, slime_frames), 'boss_king_slime': (None, KING_FORMS, king_frames), 'foe_gourd': (None, GOURD_FORMS, gourd_frames)}


def rows(sid, k=1.0):
    P_, forms, fn = SPECIES[sid]; return [fn(f, P_, k) for f in forms]


if __name__ == '__main__':
    import sys
    for sid in (sys.argv[1:] or SPECIES):
        rs = rows(sid)
        sheet([(n, im) for n, im in zip(FRAME_NAMES, rs[0])], os.path.join(PREVIEW, '%s_frames.png' % sid), scale=4 if '96' not in str(rs[0][0].size) else 2, cols=8, bg=PAL.col('grass_meadow', 4), title=sid)
        sheet([(f['name'], fr[0]) for f, fr in zip(SPECIES[sid][1], rs)], os.path.join(PREVIEW, '%s_forms.png' % sid), scale=4 if '96' not in str(rs[0][0].size) else 2, cols=5, bg=PAL.col('grass_meadow', 4), title=sid)
        rep = check_frames(sid, rs); b = used_box([im for fr in rs for im in fr[:6]])
        print(sid, 'pass', sum(r['pass'] for r in rep), '/', len(rep), 'box', b, 'field k', field_k(b))
        for r in rep:
            if not r['pass']: print(report_line(r))
