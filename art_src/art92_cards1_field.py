# 0.92.0 (cards1): the field models of region 1's 27 species (CARD_SPEC.md section 2): assets/creatures_field/<id>.png, 5 rows (forms,
# the world sheet's order and colours) of 6 frames of 80 x 64: 0 idle A, 1 idle B (breathing), 2 wind-up, 3 strike, 4 hurt, 5 felled.
# Facing right, feet on row 61, centred. They are drawn by the region's own creature rigs (art92_cr1_*.py, read-only here), which
# draw every shape on a canvas addressed in the species' world-frame coordinates and re-rasterize it k times as big (art92_cr1_rig.SC):
# at k = 1.4 to 1.9 the same creature as in the world, in the same style, with its curves, limbs and markings drawn again at about twice
# the resolution: never scaled pixels, so every art pixel is one screen pixel on the table (the card game used to blow the world
# sprite up 2-3x). k is chosen per species for its size class: small about 32-40 px tall, medium 44-52, large and bosses up to 62.
# The felled frame is new: each body plan lies down the way it can (legs folded under, head on the ground, eyes shut); a few motes of
# essence rise from it (a creature that falls turns into motes, never anything cruel).
import importlib, math, os
import numpy as np
from PIL import Image
from art92_cr1_rig import *                     # noqa: F401,F403
import art92_cr1_creatures as CC

CW, CH, FOOT = 80, 64, 61

# species -> (k, wind-up frame of the world rig (6 or 9), felled: (family function name, kwargs) or None for the hurt pose lowered)
SPEC = {
    'meadow_hopper': (1.75, 9, ('hare', dict(crouch=3, head=(-1, 3), ears=1.0, squint=True))),
    'thistle_boar': (1.65, 9, ('boar', dict(crouch=3, head=(0, 3), squint=True, ears_back=True))),
    'clover_stag': (1.1, 9, ('deer', dict(crouch=11, head=(2, 11), squint=True, ears_back=True, legs=((5, 4), (-5, -4))))),
    'dew_slime': (2.1, 9, ('slime', dict(sq=0.45, squint=True))),
    'bramble_hen': (2.0, 9, ('hen', dict(body=(0, 3), head=(1, 4), squint=True))),
    'burrow_fox': (1.6, 9, ('fox', dict(crouch=4, head=(0, 4), squint=True, ears_back=True, legs=((3, 2), (-2, -3)), tail=-0.3))),
    'honey_beetle': (2.3, 9, ('beetle', dict(crouch=3, squint=True))),
    'pasture_ram': (1.9, 9, ('ram', dict(crouch=6, head=(0, 5), squint=True, legs=((3, 2), (-2, -3))))),
    'moss_wolf': (1.62, 9, ('canine', dict(crouch=6, head=(0, 5), squint=True, ears_back=True))),
    'capling': (2.1, 9, ('capling', dict(sq=0.32, squint=True))),
    'bark_stumpkin': (2.0, 9, ('stump', dict(sq=0.25, squint=True, arms=-0.4))),
    'hollow_owl': (1.85, 9, ('owl', dict(crouch=6, squint=True, tufts_back=1.0, wings=-0.5))),
    'thorn_spider': (1.9, 9, ('spider', dict(crouch=4, squint=True))),
    'fern_raptor': (1.65, 9, ('raptor', dict(crouch=6, squint=True))),
    'elder_bear': (1.5, 9, ('bear', dict(crouch=5, head=(1, 5), squint=True, ears_back=True, legs=((3, 2), (-2, -3))))),
    'gloom_bat': (2.2, 9, ('bat', dict(flap=-1.0, squint=True))),
    'leaf_hare': (1.75, 9, ('hare', dict(crouch=3, head=(-1, 3), ears=1.0, squint=True))),
    'acorn_squirrel': (1.8, 9, ('squirrel', dict(crouch=4, squint=True))),
    'maple_stag': (1.0, 9, ('deer', dict(crouch=11, head=(2, 11), squint=True, ears_back=True, legs=((5, 4), (-5, -4))))),
    'harvest_boar': (1.7, 9, ('boar', dict(crouch=3, head=(0, 3), squint=True, ears_back=True))),
    'gourd_golem': (1.45, 9, ('golem', dict(crouch=3, squint=True, arms=-0.4))),
    'ember_owl': (1.85, 9, ('owl', dict(crouch=6, squint=True, tufts_back=1.0, wings=-0.5))),
    'thorn_fox': (1.7, 9, ('canine', dict(crouch=5, head=(0, 5), squint=True, ears_back=True))),
    'scarecrow': (1.25, 9, ('folk', 'felled')),
    'boss_king_slime': (0.8, 9, ('king', dict(sq=0.35, squint=True, crown_tip=1.0))),
    'boss_hollow_stag': (0.64, 9, ('deer', dict(crouch=11, head=(2, 11), squint=True, ears_back=True, legs=((5, 4), (-5, -4))))),
    'boss_autumn': (0.74, 6, None),
}
ORDER = list(SPEC)


def family_fn(name):
    import art92_cr1_hare as HARE, art92_cr1_boar as BOAR, art92_cr1_deer as DEER, art92_cr1_blobs as BLOBS, art92_cr1_birds as BIRDS
    import art92_cr1_bugs as BUGS, art92_cr1_heavy as HEAVY, art92_cr1_canine as CAN, art92_cr1_plants as PL, art92_cr1_odd as ODD
    import art92_cr1_folk as FOLK
    return {'hare': (HARE.side, True), 'boar': (BOAR.side, True), 'deer': (DEER.side, True), 'slime': (BLOBS.slime_side, False),
            'king': (BLOBS.king_side, False), 'hen': (BIRDS.hen_side, False), 'owl': (BIRDS.owl_side, True), 'beetle': (BUGS.beetle_side, False),
            'spider': (BUGS.spider_side, True), 'ram': (HEAVY.ram_side, True), 'bear': (HEAVY.bear_side, True), 'canine': (CAN.side, True),
            'capling': (PL.capling, False), 'stump': (PL.stump, True), 'golem': (PL.golem, False), 'raptor': (ODD.raptor_side, False),
            'squirrel': (ODD.squirrel_side, False), 'bat': (ODD.bat, False), 'folk': (FOLK.side, True)}[name]


def species_forms(sid):
    """(P, forms) of a species from its rig module."""
    M = CC.module_for(sid)
    if sid == 'burrow_fox':
        import art92_fox as FOX; return None, FOX.FORMS
    sp = M.SPECIES[sid]; return sp[0], sp[1]


def felled_frame(sid, f, P, k, rows_f):
    """The felled pose of one form."""
    spec = SPEC[sid][2]
    if spec is None: return None
    fam, kw = spec
    if fam == 'fox': fn, takes_P = None, False
    else: fn, takes_P = family_fn(fam)
    if fam == 'fox':                                                          # the pilot fox's own rig, drawn at k (as art92_cr1_fox does)
        import art92_fox as FOX
        keep = (FOX.Canvas, FOX.leg, FOX.W, FOX.H, FOX.outline)
        try:
            FOX.Canvas = lambda w, h, pal, seed=1: SC(32, k, seed); FOX.leg = lambda c, hip, foot, mat, sock, far=False: col_leg(c, hip, foot, mat, sock, far)
            FOX.W = FOX.H = cell_size(32, k); FOX.outline = outline
            return FOX.side(f, **kw)
        finally:
            FOX.Canvas, FOX.leg, FOX.W, FOX.H, FOX.outline = keep
    if fam == 'folk':
        import art92_cr1_folk as FOLK
        if 'felled' not in FOLK.POSES: FOLK.POSES['felled'] = dict(dx=-3, dy=5, lean=-0.55, act='hurt', squint=True)   # a pose of our own, in memory only
        return fn(f, P, k, 'felled')
    return fn(f, P, k, **kw) if takes_P else fn(f, k, **kw)


def essence(img, seed, rise=0):
    """Three or four motes of essence over a felled creature (pale gold), close above it."""
    a = np.array(img); op = a[..., 3] > 0
    if not op.any(): return img
    ys, xs = np.nonzero(op); top = ys.min(); x0, x1 = xs.min(), xs.max()
    rng = np.random.RandomState(seed); col = PAL.col('magic_gold', 3); col2 = PAL.col('magic_gold', 4)
    for i in range(4):
        x = int(x0 + (x1 - x0) * (0.2 + 0.2 * i) + rng.randint(-2, 3)); y = int(top - 3 - (i % 2) * 4 - rng.randint(0, 3))
        cells = [(0, 0), (1, 0), (0, 1), (1, 1)] if i == 1 else [(0, 0)]
        for dx, dy in cells:
            if 0 <= y + dy < a.shape[0] and 0 <= x + dx < a.shape[1] and not op[y + dy, x + dx]: a[y + dy, x + dx, :3] = col2 if i == 1 else col; a[y + dy, x + dx, 3] = 255
    return Image.fromarray(a, 'RGBA')


def place(img, O):
    """A rig frame (O x O, feet on row O-3, centred) into the 80 x 64 cell (feet on row 61, centred). Returns (cell, clipped?)."""
    cell = Image.new('RGBA', (CW, CH)); ox = (CW - O) // 2; oy = FOOT - (O - 3)
    a = np.array(img); op = a[..., 3] > 0
    clipped = False
    if op.any():
        ys, xs = np.nonzero(op)
        if ys.min() + oy < 0 or xs.min() + ox < 0 or xs.max() + ox >= CW or ys.max() + oy >= CH: clipped = True
    cell.alpha_composite(img.crop((max(0, -ox), max(0, -oy), O, O)), (max(0, ox), max(0, oy)))
    return cell, clipped


def dim(img):
    """The hurt pose of a felled creature that cannot lie down (a straw giant, a boss): its colours a step darker (it is spent)."""
    a = np.array(img); out = a.copy()
    for y, x in zip(*np.nonzero(a[..., 3] > 0)):
        out[y, x, :3] = PAL.darker(tuple(int(v) for v in a[y, x, :3]), 1)
    return Image.fromarray(out, 'RGBA')


import art92_cr1_rig as _RIG
_PATCH0 = _RIG.patch_for


def _patch_big(c, min_patch=3):
    """At field size a 3-4 px sliver of one tone is still a speck: merge patches up to about the size a 2 px sliver was in the world."""
    return max(_PATCH0(c, min_patch), int(round(min_patch * max(1.0, c.k) ** 2 * 0.9)))


def build(sid):
    """The species' field sheet (480 x 320), its box, eye and hit, and the frames for checks."""
    k, wind, _ = SPEC[sid]; M = CC.module_for(sid); P, forms = species_forms(sid)
    _RIG.patch_for = _patch_big
    try:
        return _build(sid, k, wind, M, P, forms)
    finally:
        _RIG.patch_for = _PATCH0


def _build(sid, k, wind, M, P, forms):
    rows = M.rows(sid, k); O = rows[0][0].size[0]
    sheet_ = Image.new('RGBA', (CW * 6, CH * 5)); cells = []; clip = 0
    for r, fr in enumerate(rows):
        f = forms[r]
        fel = felled_frame(sid, f, P, k, fr)
        if fel is None: fel = dim(fr[8])
        row_cells = []
        for i, im in enumerate([fr[0], fr[1], fr[wind], fr[7], fr[8], fel]):
            cell, cl = place(im, O); clip += cl; row_cells.append(cell)
            sheet_.alpha_composite(essence(cell, r + 3) if i == 5 else cell, (i * CW, r * CH))     # the checks see the felled body without its motes
        cells.append(row_cells)
    # the feet on row 61: a rig whose idle feet came out a pixel high at this size is set down onto the ground row (never lifted)
    lows = [int(np.nonzero((np.array(rc[0])[..., 3] > 0).any(1))[0].max()) for rc in cells]
    flying = bool(CC.species_entry(sid)[0].get('flying'))
    dy = 0 if flying else max(0, FOOT - min(lows))
    if dy:
        sheet_ = Image.new('RGBA', (CW * 6, CH * 5))
        for r, rc in enumerate(cells):
            for i, cell in enumerate(rc):
                moved = Image.new('RGBA', (CW, CH)); moved.alpha_composite(cell.crop((0, 0, CW, CH - dy)), (0, dy)); rc[i] = moved
                sheet_.alpha_composite(essence(moved, r + 3) if i == 5 else moved, (i * CW, r * CH))
    # the breath (idle B) never sinks under the ground: where a rig's breath dips the body below the idle's feet, it is set back on them
    if not flying:
        for r, rc in enumerate(cells):
            l0 = int(np.nonzero((np.array(rc[0])[..., 3] > 0).any(1))[0].max()); l1 = int(np.nonzero((np.array(rc[1])[..., 3] > 0).any(1))[0].max())
            if l1 > l0:
                up = Image.new('RGBA', (CW, CH)); up.alpha_composite(rc[1].crop((0, l1 - l0, CW, CH)), (0, 0)); rc[1] = up
                sheet_.paste(Image.new('RGBA', (CW, CH)), (CW, r * CH)); sheet_.alpha_composite(up, (CW, r * CH))
    box = used_box([c for rc in cells for c in rc[:2]])
    return sheet_, cells, box, clip


def eye_hit(sid, cells, box):
    """The eye (the head's highest dark-ink pixel cluster toward the front) and where blows land (the middle of the body), cell coordinates."""
    x, y, w, h = box
    hit = [int(x + w * 0.55), int(y + h * 0.55)]
    a = np.array(cells[0][0]); op = a[..., 3] > 0
    # the eye: the front third of the box, upper half; the darkest placed pixel there
    best = None
    for yy in range(y, y + max(1, h // 2)):
        for xx in range(x + w * 2 // 3 - 4, x + w):
            if 0 <= xx < CW and op[yy, xx]:
                L = luma(a[yy, xx, :3])
                if best is None or L < best[0] - 1e-6: best = (L, xx, yy)
    eye = [best[1], best[2]] if best else [x + w - 8, y + 6]
    return eye, hit


if __name__ == '__main__':
    import sys
    out = os.environ.get('PREVIEW_CARDS1', '/tmp/peek_cards1/sheets')
    for sid in (sys.argv[1:] or ORDER):
        sh, cells, box, clip = build(sid)
        sh.save(os.path.join(out, 'field_%s.png' % sid))
        sheet([('%d.%d' % (r, i), c) for r, rc in enumerate(cells) for i, c in enumerate(rc)], os.path.join(out, 'field_%s_4x.png' % sid), scale=3, cols=6, bg=PAL.col('sand', 4), title=sid)
        print(sid, 'box', box, 'clipped', clip)
