# 0.92.0 (cards4): the field models of region 4's 37 species (CARD_SPEC.md section 2): assets/creatures_field/<id>.png, 5 rows (the
# forms, the world sheet's order and colours) of 6 frames of 80 x 64: 0 idle A, 1 idle B (breathing), 2 wind-up, 3 strike, 4 hurt,
# 5 felled. Facing right, feet on row 61, centred. They are drawn by the region's own creature rigs (art92_cr4_*.py, read-only here),
# which draw every shape on a canvas addressed in the species' world-frame coordinates and cut it again k times as big (art92_cr4_rig.SC):
# the same creature as in the world, in the same style, its curves, limbs and markings drawn again at about twice the resolution,
# never scaled pixels, so every art pixel is one screen pixel on the table (the card game used to blow the world sprite up 2-3x).
# k is chosen per species so the standing creature is its size class's height (small about 36 px, medium 48, large 56, bosses 62),
# narrowed until every frame fits the cell. The felled frame is new: each body plan lies down the way it can (legs folded, head on the
# ground, eyes shut; a flier drops to the ground), and a few motes of essence rise from it (a creature that falls turns into motes).
import importlib, math, os, json
import numpy as np
from PIL import Image
import art92_cr4_rig as RIG
from art92_cr4_rig import PAL, P, SC, cell_size, used_box, report, report_line, sheet, luma

CW, CH, FOOT = 80, 64, 61
TARGET = {'small': 36, 'medium': 48, 'large': 56, 'boss': 62}
MODS = ['hounds', 'hoofed', 'hare', 'lizards', 'bosses', 'golems', 'floaters', 'small', 'bugs', 'folk', 'deep', 'under']

# species -> (size class, wind-up frame of the world rig (6 or 9), felled maker (M, f, P, k) -> image, its kind)
#   kind 'lie': the pose itself lies on the ground; 'drop': a flier, dropped so its lowest pixel rests on the ground; 'slump': a body that
#   cannot lie down (an armour, a golem, a robed boss): the pose sinks and leans, eyes shut, one step darker (spent).
FELL = {
    'snow_hare': ('small', 9, lambda M, f, P_, k: M.side(f, P_, k, crouch=3, hind='sit', fore='down', head=(-1, 4), ears=1.0, squint=True), 'lie'),
    'frost_lynx': ('medium', 9, lambda M, f, P_, k: M.side(f, P_, k, body=(1, 0), crouch=6, legs=((5, 3), (4, 4)), head=(1, 6), squint=True, ears_back=True, tail=0.0), 'lie'),
    'tusk_seal': ('medium', 9, lambda M, f, P_, k: M.seal_side(f, k, hump=0.0, head=(0, 3), squint=True), 'lie'),
    'ice_golem': ('large', 9, lambda M, f, P_, k: M.side(f, P_, k, body=(0, 10), legs=(3, -3), arm_n=-0.8, arm_f=-0.8, squint=True, lean=-1.0), 'slump'),
    'woolly_yak': ('large', 9, lambda M, f, P_, k: M.side(f, P_, k, body=(0, 0), crouch=6, legs=((4, 3), (3, 4)), head=(1, 6), squint=True, ears_back=True), 'lie'),
    'rime_wisp': ('small', 6, lambda M, f, P_, k: M.rime_side(f, k, dy=0, tail=0.9, squint=True), 'drop'),
    'snowcap_penguin': ('small', 9, lambda M, f, P_, k: M.peng(f, k, tilt=0, lean=-1.0, squint=True), 'slump'),
    'winter_elk': ('large', 9, lambda M, f, P_, k: M.side(f, P_, k, crouch=9, legs=((5, 4), (4, 5)), head=(2, 10), squint=True, ears_back=True), 'lie'),
    'cinder_imp': ('small', 9, lambda M, f, P_, k: M.imp(f, k, lean=-1.0, squint=True, dy=4), 'slump'),
    'magma_slime': ('small', 9, lambda M, f, P_, k: M.slime(f, k, sq=0.6, squint=True), 'lie'),
    'ash_hound': ('medium', 9, lambda M, f, P_, k: M.side(f, P_, k, body=(1, 0), crouch=6, legs=((5, 3), (4, 4)), head=(1, 6), squint=True, ears_back=True, tail=0.0), 'lie'),
    'ember_salamander': ('small', 9, lambda M, f, P_, k: M.lizard_side(f, P_, k, body=(0, 1), head=(0, 1), squint=True), 'lie'),
    'lava_golem': ('large', 9, lambda M, f, P_, k: M.side(f, P_, k, body=(0, 10), legs=(3, -3), arm_n=-0.8, arm_f=-0.8, squint=True, lean=-1.0), 'slump'),
    'soot_bat': ('small', 6, lambda M, f, P_, k: M.bat(f, k, wing=1, squint=True), 'drop'),
    'furnace_beetle': ('medium', 9, lambda M, f, P_, k: M.beetle(f, k, dy=1, squint=True), 'lie'),
    'ember_drake': ('large', 9, lambda M, f, P_, k: M.drake_side(f, P_, k, crouch=5, head=(1, 6), legs=((4, 3), (3, 4)), squint=True), 'lie'),
    'shard_lizard': ('small', 9, lambda M, f, P_, k: M.lizard_side(f, P_, k, body=(0, 1), head=(0, 1), squint=True), 'lie'),
    'prism_moth': ('small', 6, lambda M, f, P_, k: M.moth(f, k, wing=1, squint=True), 'drop'),
    'crystal_golem': ('large', 9, lambda M, f, P_, k: M.side(f, P_, k, body=(0, 10), legs=(3, -3), arm_n=-0.8, arm_f=-0.8, squint=True, lean=-1.0), 'slump'),
    'geode_crab': ('medium', 9, lambda M, f, P_, k: M.geode(f, M.GEODE, k, dy=2, squint=True), 'lie'),
    'glimmer_wisp': ('small', 6, lambda M, f, P_, k: M.glim(f, k, tail=0.9, squint=True), 'drop'),
    'quartz_ram': ('medium', 9, lambda M, f, P_, k: M.side(f, P_, k, crouch=6, legs=((4, 3), (3, 4)), head=(1, 6), squint=True, ears_back=True), 'lie'),
    'star_stag': ('large', 9, lambda M, f, P_, k: M.side(f, P_, k, crouch=9, legs=((5, 4), (4, 5)), head=(2, 10), squint=True, ears_back=True), 'lie'),
    'gem_serpent': ('medium', 9, lambda M, f, P_, k: M.serpent(f, k, rise=0.0, lunge=-0.3, squint=True), 'lie'),
    'rust_knight': ('medium', 9, lambda M, f, P_, k: M.folk.side(f, M.folk.KNIGHT, k, lean=-0.6, dy=6, squint=True), 'slump'),
    'tomb_scarab': ('small', 9, lambda M, f, P_, k: M.scarab(f, k, dy=1, squint=True), 'lie'),
    'candle_wisp': ('small', 6, lambda M, f, P_, k: M.candle(f, k, flame=0.35, squint=True), 'drop'),
    'mimic': ('medium', 9, lambda M, f, P_, k: M.mimic(f, k, gape=0.0, squint=True), 'lie'),
    'gargoyle': ('medium', 9, lambda M, f, P_, k: M.gargoyle(f, k, dy=2, squint=True), 'slump'),
    'archive_serpent': ('medium', 9, lambda M, f, P_, k: __import__('art92_cr4_bugs').serpent(f, k, rise=0.0, lunge=-0.3, squint=True), 'lie'),
    'boss_tundra': ('boss', 9, lambda M, f, P_, k: M.gh_side(f, k, crouch=4, head=(0, 4), squint=True), 'lie'),
    'boss_volcanic': ('boss', 9, lambda M, f, P_, k: M.rex_side(f, k, body=(-2, 3), head=(0, 4), squint=True, tail=0.8), 'slump'),
    'boss_crystal': ('boss', 9, lambda M, f, P_, k: M.queen_side(f, k, dy=2, staff=24.0, lean=-2.0, squint=True), 'slump'),
    'boss_iron_warden': ('boss', 9, lambda M, f, P_, k: M.warden_side(f, k, dy=2, lean=-1.6, squint=True, arm_n=-0.4), 'slump'),
    'boss_wyrm': ('boss', 9, lambda M, f, P_, k: M.wyrm_side(f, k, rise=-0.4, sway=-3.0, squint=True), 'slump'),
    'boss_lich_owl': ('boss', 9, lambda M, f, P_, k: M.owl_side(f, k, dy=2, squint=True, lean=-2.0), 'slump'),
    'boss_final': ('boss', 9, lambda M, f, P_, k: M.king_side(f, k, dy=2, staff=25.0, lean=-2.0, squint=True), 'slump'),
}
ORDER = list(FELL)


def module_for(sid):
    for m in MODS:
        M = importlib.import_module('art92_cr4_' + m)
        if sid in getattr(M, 'SPECIES', {}): return M
    raise KeyError(sid)


def species_parts(sid):
    """(module, P (or None), forms) of a species from its rig module."""
    M = module_for(sid); e = M.SPECIES[sid]; P_ = None; forms = None
    for x in e:
        if isinstance(x, list) and x and isinstance(x[0], dict): forms = x
        elif isinstance(x, dict) and P_ is None: P_ = x
    if sid == 'rust_knight': import art92_cr4_folk as folk; M.folk = folk
    if sid == 'geode_crab': P_ = M.GEODE
    return M, P_, forms


def species_size(sid):
    for rel in ('data/creatures.json',):
        for s in json.load(open(P(rel))):
            if s['id'] == sid: return int(s['size'])
    raise KeyError(sid)


def _bottom(img):
    a = np.array(img)[..., 3] > 0
    return int(np.nonzero(a.any(1))[0].max()) if a.any() else None


def to_ground(img, O):
    """A flier's felled frame: moved down so its lowest pixel rests on the outline row of the feet (O - 2)."""
    b = _bottom(img)
    if b is None or b >= O - 2: return img
    d = (O - 2) - b; out = Image.new('RGBA', img.size); out.alpha_composite(img.crop((0, 0, img.width, img.height - d)), (0, d)); return out


def dim(img):
    """A spent body: its colours a step darker along their own ramps."""
    a = np.array(img); out = a.copy(); cache = {}
    for y, x in zip(*np.nonzero(a[..., 3] > 0)):
        c = (int(a[y, x, 0]), int(a[y, x, 1]), int(a[y, x, 2]))
        if c not in cache: cache[c] = PAL.darker(c, 1)
        out[y, x, :3] = cache[c]
    return Image.fromarray(out, 'RGBA')


def essence(img, seed):
    """Four motes of essence rising close above a felled creature (pale gold), one of them 2 x 2."""
    a = np.array(img); op = a[..., 3] > 0
    if not op.any(): return img
    ys, xs = np.nonzero(op); top = ys.min(); x0, x1 = xs.min(), xs.max()
    rng = np.random.RandomState(seed); col = PAL.col('magic_gold', 3); col2 = PAL.col('magic_gold', 4)
    for i in range(4):
        x = int(x0 + (x1 - x0) * (0.2 + 0.2 * i) + rng.randint(-2, 3)); y = int(top - 3 - (i % 2) * 4 - rng.randint(0, 3))
        cells = [(0, 0), (1, 0), (0, 1), (1, 1)] if i == 1 else [(0, 0)]
        for dx, dy in cells:
            if 1 <= y + dy < a.shape[0] and 1 <= x + dx < a.shape[1] - 1 and not op[y + dy, x + dx]:
                a[y + dy, x + dx, :3] = col2 if i == 1 else col; a[y + dy, x + dx, 3] = 255
    return Image.fromarray(a, 'RGBA')


_PATCH0 = RIG.patch_for


def _patch_big(c, min_patch=3):
    """At field size a 3-4 px sliver of one tone is still a speck: merge patches up to about the size a 2 px sliver was in the world."""
    return max(_PATCH0(c, min_patch), int(round(min_patch * max(1.0, c.kout) ** 2 * 0.9)))


def six(sid, M, P_, f, k, wind):
    """The six field frames of one form at size k (O x O each, feet on row O - 3)."""
    fr = _form_frames(M, sid, f, P_, k)
    cls, _, mk, how = FELL[sid]
    fel = mk(M, f, P_, k); O = fr[0].size[0]
    if how == 'slump': fel = dim(fel)
    if how == 'drop' or sid == 'boss_lich_owl': fel = to_ground(fel, O)                    # a flier (and the ghost) drops to the ground when felled
    return [fr[0], fr[1], fr[wind], fr[7], fr[8], fel]


def _form_frames(M, sid, f, P_, k):
    e = M.SPECIES[sid]
    for x in e:
        if callable(x):
            try: return x(f, k)
            except TypeError: return x(f, P_, k)
    return M.frames(f, P_, k)


def fit_k(sid):
    """The size factor that makes the standing creature its class's height, narrowed until every frame of the first form fits the cell."""
    M, P_, forms = species_parts(sid); S = species_size(sid); cls, wind = FELL[sid][0], FELL[sid][1]
    r1 = six(sid, M, P_, forms[0], 1.0, wind); b = used_box(r1[:2]); h1, w1 = b[3], b[2]
    k = TARGET[cls] / float(h1); k = min(k, 72.0 / w1)
    if cls != 'boss': k = min(k, 2.6)
    for _ in range(14):
        r = six(sid, M, P_, forms[0], k, wind); O = r[0].size[0]; dx, dy = offsets(r, O)
        ub = used_box(r); x0, y0, x1 = ub[0] + dx, ub[1] + dy, ub[0] + ub[2] + dx
        if x0 >= 1 and x1 <= CW - 1 and y0 >= 1: return k
        k *= 0.95
    return k


def offsets(r, O):
    """Where a rig frame goes in the cell: its feet row on row 61, its standing box (frames 0-1) centred."""
    cx = used_box(r[:2]); dx = int(round(CW / 2.0 - (cx[0] + cx[2] / 2.0))); dy = FOOT - (O - 3)
    return dx, dy


def place(im, dx, dy):
    a = np.array(im); h, w = a.shape[:2]; out = np.zeros((CH, CW, 4), np.uint8)
    for y in range(h):
        yy = y + dy
        if not (0 <= yy < CH): continue
        x0 = max(0, -dx); x1 = min(w, CW - dx)
        if x1 > x0: out[yy, x0 + dx:x1 + dx] = a[y, x0:x1]
    return Image.fromarray(out, 'RGBA')


def find_eye(img, f):
    """The eye in frame 0: pixels of the form's eye colour, the frontmost cluster (the creature faces right)."""
    a = np.array(img)
    if 'eye' not in f: return None
    col = PAL.col(*f['eye'])
    m = (a[..., 3] > 0) & (a[..., 0] == col[0]) & (a[..., 1] == col[1]) & (a[..., 2] == col[2])
    if not m.any(): return None
    ys, xs = np.nonzero(m); i = np.argsort(-xs + ys * 0.2)[:2]
    return [int(round(xs[i].mean())), int(round(ys[i].mean()))]


def snap_ground(fr, ref, O, S):
    """0.92.0 (cards4): a frame that stands on the ground in the world (its lowest pixel on row S - 2 at k = 1) stands on the ground on the
    table too: drawn bigger, a belly or a shell whose edge falls a fraction of a pixel short of the feet row rounds a row or two short;
    such a frame is moved down (at most 3 px) so its lowest pixel is on row O - 2 again. Frames off the ground are left alone."""
    out = []
    for im, r1 in zip(fr, ref):
        b1 = _bottom(r1); bk = _bottom(im)
        if b1 is not None and bk is not None and b1 == S - 2 and 0 < (O - 2) - bk <= 3:
            d = (O - 2) - bk; moved = Image.new('RGBA', im.size); moved.alpha_composite(im.crop((0, 0, im.width, im.height - d)), (0, d)); im = moved
        out.append(im)
    return out


def build(sid, k=None):
    """The species' field sheet (480 x 320), its data entry (box, eye, hit), the cells (for checks) and k."""
    _RIGP = RIG.patch_for; RIG.patch_for = _patch_big
    try:
        M, P_, forms = species_parts(sid); wind = FELL[sid][1]
        k = k or fit_k(sid)
        cells = []; dxy = None
        S = species_size(sid)
        for r, f in enumerate(forms):
            fr = six(sid, M, P_, f, k, wind); O = fr[0].size[0]
            fr = snap_ground(fr, six(sid, M, P_, f, 1.0, wind), O, S)
            if dxy is None: dxy = offsets(fr, O)
            row = [place(im, *dxy) for im in fr]
            row[5] = essence(row[5], r + 3)
            cells.append(row)
    finally:
        RIG.patch_for = _RIGP
    sh = Image.new('RGBA', (CW * 6, CH * 5))
    for r, row in enumerate(cells):
        for i, im in enumerate(row): sh.alpha_composite(im, (i * CW, r * CH))
    box = used_box(cells[0][:2])
    eye = find_eye(cells[0][0], forms[0]) or [box[0] + int(box[2] * 0.8), box[1] + int(box[3] * 0.25)]
    hit = [box[0] + box[2] // 2, box[1] + int(box[3] * 0.5)]
    return sh, cells, dict(box=[int(v) for v in box], eye=[int(v) for v in eye], hit=[int(v) for v in hit]), k


if __name__ == '__main__':
    import sys
    out = os.environ.get('PREVIEW_CARDS4', '/tmp/peek_cards4/sheets'); os.makedirs(out, exist_ok=True)
    for sid in (sys.argv[1:] or ORDER):
        sh, cells, ent, k = build(sid)
        sheet([('%d.%d' % (r, i), c) for r, rc in enumerate(cells) for i, c in enumerate(rc)], os.path.join(out, 'field_%s.png' % sid), scale=3, cols=6,
              bg=PAL.col('sand', 4), title='%s k %.2f' % (sid, k))
        sh.save(os.path.join(out, 'raw_field_%s.png' % sid)); print(sid, 'k %.2f' % k, ent)
