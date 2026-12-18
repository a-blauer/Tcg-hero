# 0.92.0 (cards2): the field models of region 2's species, the caves' six and four bosses (CARD_SPEC.md section 2): the creatures
# standing on the card-game table. assets/creatures_field/<id>.png: 5 rows (forms, the world sheet's order and colours) x 6 frames of
# 80 x 64: 0 idle A, 1 idle B (breathing), 2 wind-up, 3 strike, 4 hurt, 5 felled. Facing right, feet on row 61, centred.
# They are the creature helpers' own rigs (art92_cr2_*.py for the Tidelands and their bosses, art92_cr4_under.py / _deep.py for the
# caves and the Broodmother; read only here), drawn again at the field's size: every shape is cut again at the new size, never scaled
# pixels, so the model is about twice as detailed as the world sprite and matches it in every colour and part (the card game used to
# blow the world sprite up 2-3x). The size factor k is fitted per species to its size class (small about 32-40 px tall, medium 44-52,
# large and bosses up to 62) and narrowed until every frame of every form fits the cell. Idle, wind-up, strike and hurt are the rig's
# own poses (the deep wind-up where it reads better); felled is new: each body plan rests the way it can (legs folded or drawn in, head
# down, eyes shut; a floater sinks to the sand), with a few motes of essence rising from it (a creature that falls turns into motes).
import importlib, math, os, json
import numpy as np
from PIL import Image
from art92_cr2_rig import PAL, P, used_box, report, report_line, sheet, luma

CW, CH, FEET = 80, 64, 61
TARGET = {'small': 36, 'medium': 48, 'large': 56, 'boss': 62}
KMAX = {'small': 2.4, 'medium': 2.2, 'large': 1.8, 'boss': 1.0}


def _cr2(name):
    return importlib.import_module('art92_cr2_' + name)


def _cr4(name):
    return importlib.import_module('art92_cr4_' + name)


# species: (module loader, size class, wind-up frame, felled(module, f, P, k) -> image, drop: lower the felled frame onto the sand)
# The felled poses use each rig's own parameters: squint (eyes shut), crouch / tuck / legs drawn in, the head lowered.
FIELD = {
    # ---- Saltwind Coast
    'tide_crab': (lambda: _cr2('shore'), 'small', 9, lambda m, f, P_, k: m.crab(f, P_, k, claws='guard', squint=True, crouch=1.8, lean=0.0), False),
    'salt_gull': (lambda: _cr2('birds'), 'small', 9, lambda m, f, P_, k: m.bird_side(f, P_, k, crouch=3.6, head=(-0.6, 2.6), squint=True, lean=-0.4), False),
    'shore_seal': (lambda: _cr2('beasts'), 'medium', 6, lambda m, f, P_, k: m.seal_side(f, k, head=(0.4, 1.6), squint=True), False),
    'reef_jelly': (lambda: _cr2('jellies'), 'small', 6, lambda m, f, P_, k: m.jelly(f, P_, k, pulse=0.6, crumple=1.0, squint=True, phase=2.0), True),
    'tidepool_snail': (lambda: _cr2('shore'), 'medium', 9, lambda m, f, P_, k: m.snail_side(f, P_, k, tuck=1.0, squint=True, stalk=0.2), False),
    'surf_otter': (lambda: _cr2('beasts'), 'small', 9, lambda m, f, P_, k: m.otter_side(f, k, crouch=1.6, head=(0.4, 2.0), squint=True, tail=-0.4), False),
    'sea_serpent': (lambda: _cr2('serpents'), 'large', 9, lambda m, f, P_, k: m.coil_side(f, P_, k, rise=0.35, lean=0.4, squint=True, flinch=0.6), False),
    'harbor_pelican': (lambda: _cr2('birds'), 'medium', 9, lambda m, f, P_, k: m.bird_side(f, P_, k, crouch=3.2, neck_k=0.7, head=(-0.6, 3.0), squint=True), False),
    # ---- Mirefen
    'bog_toad': (lambda: _cr2('frogs'), 'medium', 9, lambda m, f, P_, k: m.toad_side(f, P_, k, crouch=2.6, tilt=-1.6, legs='gather', squint=True), False),
    'mire_slime': (lambda: _cr2('slimes'), 'small', 9, lambda m, f, P_, k: m.mire_side(f, k, sq=0.6, squint=True, reed_sway=1.0), False),
    'reed_heron': (lambda: _cr2('birds'), 'medium', 9, lambda m, f, P_, k: m.bird_side(f, P_, k, crouch=6.0, neck_k=0.6, head=(-0.8, 4.0), squint=True), False),
    'marsh_snapper': (lambda: _cr2('reptiles'), 'medium', 9, lambda m, f, P_, k: m.turtle_side(f, P_, k, head_out=-0.6, legs_in=1.0, squint=True), False),
    'mud_eel': (lambda: _cr2('serpents'), 'small', 9, lambda m, f, P_, k: m.eel_side(f, P_, k, phase=1.6, squint=True), False),
    'lantern_jelly': (lambda: _cr2('jellies'), 'medium', 6, lambda m, f, P_, k: m.jelly(f, P_, k, pulse=0.6, crumple=1.0, squint=True, phase=2.0), True),
    'bloom_shambler': (lambda: _cr2('shrooms'), 'medium', 9, None, False),
    'fen_croc': (lambda: _cr2('reptiles'), 'large', 9, lambda m, f, P_, k: m.croc_side(f, P_, k, squint=True, crouch=1.0), False),
    # ---- Sporehollow
    'glow_capling': (lambda: _cr2('shrooms'), 'small', 9, lambda m, f, P_, k: m.capling(f, k, crouch=2.0, squint=True, lean=-0.4), False),
    'spore_slime': (lambda: _cr2('slimes'), 'small', 9, lambda m, f, P_, k: m.spore_side(f, k, sq=0.6, squint=True, nod=0.6), False),
    'mycelid': (lambda: _cr2('shrooms'), 'medium', 9, None, False),
    'puff_moth': (lambda: _cr2('beasts'), 'small', 6, lambda m, f, P_, k: m.moth(f, k, beat=-1.0, squint=True, curl=1.0), True),
    'rot_toad': (lambda: _cr2('frogs'), 'medium', 6, lambda m, f, P_, k: m.toad_side(f, P_, k, crouch=2.6, tilt=-1.6, legs='gather', squint=True), False),
    'stalker_spider': (lambda: _cr2('beasts'), 'medium', 9, lambda m, f, P_, k: m.spider(f, k, crouch=3.0, squint=True), False),
    'shelf_tortoise': (lambda: _cr2('reptiles'), 'large', 9, lambda m, f, P_, k: m.turtle_side(f, P_, k, head_out=-0.6, legs_in=1.0, squint=True), False),
    'elder_morel': (lambda: _cr2('shrooms'), 'large', 9, None, False),
    # ---- the caves (cr4's rigs)
    'cave_bat': (lambda: _cr4('under'), 'small', 9, lambda m, f, P_, k: m.cave_bat(f, k, wing=2, squint=True), True),
    'ore_crawler': (lambda: _cr4('under'), 'medium', 9, lambda m, f, P_, k: m.crawler(f, k, tuck=True, squint=True), False),
    'blind_newt': (lambda: _cr4('under'), 'small', 9, lambda m, f, P_, k: m.newt(f, k, squint=True), False),
    'stalag_crab': (lambda: _cr4('under'), 'medium', 9, lambda m, f, P_, k: m.stalag(f, k, hide=True, squint=True), False),
    'gloom_slime': (lambda: _cr4('under'), 'small', 9, lambda m, f, P_, k: m.gloom(f, k, sq=0.6, squint=True), False),
    'tunnel_worm': (lambda: _cr4('under'), 'large', 9, lambda m, f, P_, k: m.worm(f, k, phase=0.0, rear=-0.6, squint=True), False),
    # ---- bosses
    'boss_coast': (lambda: _cr2('jellies'), 'boss', 9, None, False),
    'boss_swamp': (lambda: _cr2('reptiles'), 'boss', 9, lambda m, f, P_, k: m.turtle_side(f, P_, k, head_out=-0.4, legs_in=1.0, squint=True), False),
    'boss_fungal': (lambda: _cr2('shrooms'), 'boss', 9, None, False),
    'boss_broodmother': (lambda: _cr4('deep'), 'boss', 9, lambda m, f, P_, k: m.brood_side(f, k, crouch=1.0, squint=True), False),
}
ORDER = list(FIELD)


def family(sid):
    """(module, P, forms, frames(f, P, k) -> 15 frames)"""
    m = FIELD[sid][0]()
    e = m.SPECIES[sid]
    if m.__name__.startswith('art92_cr4'):
        forms, fn = e[0], e[1]; return m, None, forms, (lambda f, P_, k, fn=fn: fn(f, k))
    if len(e) == 2:                                                            # the slimes: (forms, frames(f, k))
        forms, fn = e; return m, None, forms, (lambda f, P_, k, fn=fn: fn(f, k))
    return m, e[0], e[1], e[2]


def species_size(sid):
    for s in json.load(open(P('data/creatures.json'))):
        if s['id'] == sid: return int(s['size'])
    raise KeyError(sid)


def felled_of(sid, m, f, P_, k, fr):
    """The felled pose: the rig's own resting pose, or for a body plan that cannot lie down (a walking plant, a fungus figure, the
    Tide Mother) its hurt pose a step darker (spent)."""
    fn = FIELD[sid][3]
    if fn is None: return dim(fr[8])
    return fn(m, f, P_, k)


def dim(img):
    """Every opaque pixel a step darker along its own ramp (a spent creature)."""
    a = np.array(img); out = a.copy()
    for y, x in zip(*np.nonzero(a[..., 3] > 0)):
        out[y, x, :3] = PAL.darker(tuple(int(v) for v in a[y, x, :3]), 1)
    return Image.fromarray(out, 'RGBA')


def frames_at(sid, k, only=None):
    """The six field frames of every form at size k, each the rig's own O x O frame (feet on row O - 3)."""
    m, P_, forms, fn = family(sid); wind = FIELD[sid][2]; out = []
    for i, f in enumerate(forms):
        if only is not None and i not in only: out.append(None); continue
        fr = fn(f, P_, k); out.append([fr[0], fr[1], fr[wind], fr[7], fr[8], felled_of(sid, m, f, P_, k, fr)])
    return out


def size_class(sid):
    S = species_size(sid)
    for cls in ('boss', 'large', 'medium', 'small'):
        if cls == FIELD[sid][1]: return cls
    return 'small' if S <= 32 else ('medium' if S <= 48 else ('large' if S <= 64 else 'boss'))


def fit_k(sid):
    """The size factor that makes the standing creature its class's height (or its width fit), narrowed until every frame of the
    common form fits the cell with a pixel to spare."""
    cls = size_class(sid)
    r1 = frames_at(sid, 1.0, only=(0,))[0]; b = used_box(r1[:2]); h1, w1 = b[3], b[2]
    k = min(TARGET[cls] / float(h1), 68.0 / w1, KMAX[cls])
    for _ in range(14):
        r = frames_at(sid, k, only=(0,))[0]; O = r[0].size[0]
        ub = used_box(r); cx = used_box(r[:2]); dx = int(round(CW / 2.0 - (cx[0] + cx[2] / 2.0))); dy = FEET - (O - 3)
        x0, y0, x1, y1 = ub[0] + dx, ub[1] + dy, ub[0] + ub[2] + dx, ub[1] + ub[3] + dy
        if x0 >= 1 and x1 <= CW - 1 and y0 >= 1 and y1 <= CH: return k, dx, dy
        k *= 0.95
    return k, dx, dy


def grounded(sid):
    """Whether the species stands on the ground (its feet on row 61) or floats above it (a jelly, a bat, the Tide Mother; the Puff Moth
    hovers low in its own frame, as its world sheet does)."""
    if sid == 'puff_moth': return False
    for s in json.load(open(P('data/creatures.json'))):
        if s['id'] == sid: return not bool(s.get('flying', False))
    return True


def place(im, dx, dy):
    """A rig frame into the 80 x 64 cell at the offset (whole pixels; nothing scaled)."""
    a = np.array(im); h, w = a.shape[:2]; out = np.zeros((CH, CW, 4), np.uint8)
    for y in range(h):
        yy = y + dy
        if not (0 <= yy < CH): continue
        x0 = max(0, -dx); x1 = min(w, CW - dx)
        if x1 > x0: out[yy, x0 + dx:x1 + dx] = a[y, x0:x1]
    return Image.fromarray(out, 'RGBA')


def drop_to(img, row=FEET + 1):
    """Lower a floater's felled frame so its lowest pixel lies on the sand (the outline row under the feet)."""
    a = np.array(img); op = a[..., 3] > 0
    if not op.any(): return img
    low = np.nonzero(op.any(1))[0].max(); d = row - low
    if d <= 0: return img
    out = np.zeros_like(a); out[d:] = a[:-d]; return Image.fromarray(out, 'RGBA')


def essence(img, seed):
    """Four motes of essence (pale gold) rising close over a felled creature: it turns into motes, nothing cruel."""
    a = np.array(img); op = a[..., 3] > 0
    if not op.any(): return img
    ys, xs = np.nonzero(op); top = ys.min(); x0, x1 = xs.min(), xs.max()
    rng = np.random.RandomState(seed); c1 = PAL.col('magic_gold', 3); c2 = PAL.col('magic_gold', 4)
    for i in range(4):
        x = int(x0 + (x1 - x0) * (0.2 + 0.2 * i) + rng.randint(-2, 3)); y = int(top - 3 - (i % 2) * 4 - rng.randint(0, 3))
        cells = [(0, 0), (1, 0), (0, 1), (1, 1)] if i == 1 else [(0, 0)]
        for ddx, ddy in cells:
            if 0 <= y + ddy < a.shape[0] and 0 <= x + ddx < a.shape[1] and not op[y + ddy, x + ddx]:
                a[y + ddy, x + ddx, :3] = c2 if i == 1 else c1; a[y + ddy, x + ddx, 3] = 255
    return Image.fromarray(a, 'RGBA')


def find_eye(img, f):
    """The eye in frame 0: pixels of the form's eye colour, the frontmost cluster (the creature faces right)."""
    a = np.array(img); col = PAL.col(*f['eye']) if 'eye' in f else None
    if col is None: return None
    m = (a[..., 3] > 0) & (a[..., 0] == col[0]) & (a[..., 1] == col[1]) & (a[..., 2] == col[2])
    if not m.any(): return None
    ys, xs = np.nonzero(m); i = np.argsort(-xs + ys * 0.2)[:2]
    return [int(round(xs[i].mean())), int(round(ys[i].mean()))]


EYE_HINT = {}          # species whose eye colour is shared by other parts: (fx, fy) of the box, filled in where needed


def build(sid):
    """The field sheet of one species (480 x 320), its cells, its data entry and the size factor."""
    return _build(sid)


def _build(sid):
    k, dx, dy = fit_k(sid)
    m, P_, forms, fn = family(sid)
    rows = frames_at(sid, k)
    if not grounded(sid): pass
    else:                                                                      # settle a grounded creature onto the feet row exactly
        a0 = np.array(place(rows[0][0], dx, dy)); op = a0[..., 3] > 0
        if op.any():
            low = int(np.nonzero(op.any(1))[0].max())
            st = [PAL.step_of(tuple(int(v) for v in a0[low, x, :3])) for x in np.nonzero(op[low])[0]]
            outl = sum(1 for s_ in st if s_ is not None and (s_[1] <= 1 or s_[0] == 'ink')) >= max(1, len(st) // 2)
            dy += (FEET + 1 if outl else FEET) - low
    cells = []
    for ri, r in enumerate(rows):
        rc = [place(im, dx, dy) for im in r]
        if FIELD[sid][4]: rc[5] = drop_to(rc[5])
        rc[5] = essence(rc[5], ri + 3)
        cells.append(rc)
    sheet_ = Image.new('RGBA', (CW * 6, CH * 5), (0, 0, 0, 0))
    for ri, r in enumerate(cells):
        for fi, im in enumerate(r): sheet_.alpha_composite(im, (fi * CW, ri * CH))
    box = used_box(cells[0][:2])
    eye = None
    if sid in EYE_HINT: eye = [box[0] + int(box[2] * EYE_HINT[sid][0]), box[1] + int(box[3] * EYE_HINT[sid][1])]
    if eye is None: eye = find_eye(cells[0][0], forms[0])
    if eye is None or not (box[0] <= eye[0] < box[0] + box[2] and box[1] <= eye[1] < box[1] + box[3]):
        eye = [box[0] + int(box[2] * 0.8), box[1] + int(box[3] * 0.3)]
    hit = [box[0] + box[2] // 2, box[1] + int(box[3] * 0.5)]
    return sheet_, cells, dict(box=[int(v) for v in box], eye=[int(v) for v in eye], hit=[int(v) for v in hit]), k


if __name__ == '__main__':
    import sys
    out = os.environ.get('PREVIEW_CARDS2', '/tmp/peek_cards2/sheets'); os.makedirs(out, exist_ok=True)
    for sid in (sys.argv[1:] or ORDER):
        sh, cells, ent, k = build(sid)
        print(sid, 'k %.2f' % k, ent)
        sheet([('%d.%d' % (r, i), im) for r, row in enumerate(cells) for i, im in enumerate(row)], os.path.join(out, 'field_%s.png' % sid),
              scale=3, cols=6, bg=PAL.col('sand', 4), title=sid)
