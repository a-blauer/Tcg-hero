# 0.92.0 (cards3): the Drylands' field models: the creatures standing on the card-game table (CARD_SPEC.md 2).
# Each species: 5 rows (its forms, the world sheet's colours) x 6 frames of 80 x 64: idle A, idle B (a breath), wind-up, strike, hurt,
# felled; facing right, feet on row 61, centred. They are the region 3 creature helper's own rigs (art92_cr3_*.py, read only here),
# drawn again at the field's size instead of the world sprite blown up 2-3x: every shape is cut again at the new size, so the model is
# about twice as detailed as the world sprite (a boss, already large in the world, is drawn smaller to fit the cell) and matches it
# in every colour and part. Idle, wind-up, strike and hurt are the rig's own poses (the deep wind-up where it reads better); felled is
# the rig's own parts collapsed: body down on the ground, head down, eyes shut.
import importlib, math, os, json
import numpy as np
from PIL import Image
from art92_cr3_rig import (PAL, P, SC, cell_size, used_box, report, report_line, sheet)
from art92_cards3_kit import C, write_keyed, palette_ok, PREVIEW

CW, CH, FEET = 80, 64, 61
FLYERS = ('storm_hawk', 'dust_devil')                       # drawn in the air at the height their world sheet carries
TARGET = {'small': 36, 'medium': 48, 'large': 56, 'boss': 62}


def _canid(m, f, P_, k):
    return m.side(f, P_, k, body=(1, 0), crouch=8, legs=((6, 3), (5, 4)), neck=5, head=(2, 2), squint=True, ears_back=True, tail=0.15)


def _fl(name):
    return name


# species: (family module, size class, wind-up frame, felled maker(mod, f, P, k) -> image)
FIELD = {
    'dust_jackal': ('art92_cr3_canids', 'medium', 9, lambda m, f, P_, k: m.side(f, P_, k, body=(1, 0), crouch=8, legs=((6, 3), (5, 4)), neck=5, head=(2, 2), squint=True, ears_back=True, tail=0.15)),
    'laughing_hyena': ('art92_cr3_canids', 'medium', 9, lambda m, f, P_, k: m.side(f, P_, k, body=(1, 0), crouch=7, legs=((6, 3), (5, 4)), neck=4, head=(2, 2), squint=True, ears_back=True, tail=0.1)),
    'thunder_ram': ('art92_cr3_hoofed', 'medium', 9, lambda m, f, P_, k: m.ram_side(f, P_, k, body=(0, 0), crouch=7, legs=((4, 2), (3, 3)), head=(0, 4), squint=True)),
    'mesa_ram': ('art92_cr3_hoofed', 'medium', 9, lambda m, f, P_, k: m.ibex_side(f, P_, k, body=(0, 0), crouch=8, legs=((4, 2), (3, 3)), head=(0, 5), squint=True, tail=0.0)),
    'plains_bison': ('art92_cr3_hoofed', 'large', 9, lambda m, f, P_, k: m.bison_side(f, P_, k, body=(0, 0), crouch=8, legs=((4, 2), (3, 3)), head=(0, 4), squint=True, tail=0.0)),
    'sand_skink': ('art92_cr3_reptiles', 'small', 9, lambda m, f, P_, k: m.lizard_side(f, P_, k, body=(0, 1.0), head=(0, 1.2), tail=-0.3, squint=True, prop=0.0)),
    'clay_lizard': ('art92_cr3_reptiles', 'small', 9, lambda m, f, P_, k: m.lizard_side(f, P_, k, body=(0, 1.0), head=(0, 1.2), tail=-0.3, squint=True, prop=0.0)),
    'sun_cobra': ('art92_cr3_reptiles', 'medium', 9, lambda m, f, P_, k: m.cobra_side(f, P_, k, rear=0.25, lean=1.5, hood=0.3, squint=True, sink=P_.get('sink', 0.0))),
    'grass_viper': ('art92_cr3_reptiles', 'small', 9, lambda m, f, P_, k: m.viper_side(f, P_, k, phase=2.4, squint=True)),
    'dune_scorpion': ('art92_cr3_bugs', 'medium', 9, lambda m, f, P_, k: m.scorpion_side(f, P_, k, body=(0, 1), cock=-0.3, claws=0.0, squint=True, crouch=2)),
    'bone_beetle': ('art92_cr3_bugs', 'small', 9, lambda m, f, P_, k: m.beetle_side(f, P_, k, body=(0, 1), squint=True, crouch=2)),
    'steppe_runner': ('art92_cr3_birds', 'medium', 9, lambda m, f, P_, k: m.walker_side(f, P_, k, crouch=6, neck=-2.0, head=(1, 4), wing=0.3, squint=True, tail=-0.2)),
    'dune_strider': ('art92_cr3_birds', 'large', 9, lambda m, f, P_, k: m.walker_side(f, P_, k, crouch=10, neck=-2.4, head=(2, 8), wing=0.4, squint=True)),
    'carrion_bird': ('art92_cr3_birds', 'medium', 9, lambda m, f, P_, k: m.walker_side(f, P_, k, crouch=6, neck=-2.0, head=(1, 4), wing=0.8, squint=True)),
    'storm_hawk': ('art92_cr3_birds', 'medium', 9, lambda m, f, P_, k: m.hawk_side(f, P_, k, flap=-0.2, body=(0, 8), squint=True)),
    'dome_tortoise': ('art92_cr3_misc', 'large', 9, lambda m, f, P_, k: m.tortoise_side(f, P_, k, tuck=1.0, squint=True)),
    'prairie_pup': ('art92_cr3_misc', 'small', 9, lambda m, f, P_, k: m.pup_side(f, P_, k, pose='run', step=0, body=(0, 1.5), squint=True)),
    'prickle_walker': ('art92_cr3_misc', 'medium', 9, lambda m, f, P_, k: m.cactus(f, P_, k, arms=(-1.0, -1.0), lean=3.0, bend=2.4, squint=True), 0.30),
    'dust_devil': ('art92_cr3_misc', 'small', 9, lambda m, f, P_, k: m.devil(f, P_, k, spin=2, lean=-1.5, puff=3.5, squint=True, angry=0.0), 0.45),
    'tar_slime': ('art92_cr3_misc', 'small', 9, lambda m, f, P_, k: m.slime(f, P_, k, squash=1.0, squint=True)),
    'rib_stalker': ('art92_cr3_bones', 'medium', 9, lambda m, f, P_, k: m.stalker_side(f, P_, k, crouch=6, head=(1, 4), tail=-0.2, squint=True)),
    'bone_colossus': ('art92_cr3_bones', 'large', 9, lambda m, f, P_, k: m.colossus(f, P_, k, crouch=5, lean=3.5, arms=(-0.6, -0.6), squint=True, glow=0.2), 0.25),
    'sandstone_golem': ('art92_cr3_golems', 'large', 9, lambda m, f, P_, k: m.golem(f, P_, k, crouch=5, lean=3.5, arms=(-0.6, -0.6), squint=True)),
    'stone_sentinel': ('art92_cr3_golems', 'large', 9, lambda m, f, P_, k: m.golem(f, P_, k, crouch=5, lean=3.5, arms=(-0.6, -0.6), squint=True)),
    'boss_desert': ('art92_cr3_bosses', 'boss', 9, lambda m, f, P_, k: m.colossus_mod.colossus(f, k, lean=-4.0, heap=1.0, squint=True, crack=True, bob=3.0)),
    'boss_steppe': ('art92_cr3_bosses', 'boss', 9, lambda m, f, P_, k: m.sentinel_mod.sentinel(f, k, rear=0.0, hurt=2.0, squint=True), 0.30),
    'boss_barrens': ('art92_cr3_bosses', 'boss', 9, lambda m, f, P_, k: m.walker_mod.walker(f, k, rear=-0.8, hurt=1.0, squint=True, jaw=0.3), 0.30),
}


def family(sid):
    modname = FIELD[sid][0]; m = importlib.import_module(modname)
    if modname == 'art92_cr3_bosses':
        m.colossus_mod = importlib.import_module('art92_cr3_boss_colossus'); m.sentinel_mod = importlib.import_module('art92_cr3_boss_sentinel')
        m.walker_mod = importlib.import_module('art92_cr3_boss_walker')
        forms, fn = m.SPECIES[sid]; return m, None, forms, (lambda f, P_, k: fn(f, k))
    e = m.SPECIES[sid]
    if len(e) == 2: return m, e[0], e[1], m.frames
    return m, e[0], e[1], e[2]


def species_size(sid):
    for s in json.load(open(P('data/creatures.json'))):
        if s['id'] == sid: return int(s['size'])
    raise KeyError(sid)


def sink(im, frac, O):
    """Felled, for something that does not lie down (a cactus, a whirlwind, a statue, a frame of bones): it sinks into the ground it
    stood on, `frac` of its height under, the cut edge darkened like an outline and a low heap of dust round its foot."""
    a = np.array(im); op = a[..., 3] > 0
    if not op.any(): return im
    ys, xs = np.nonzero(op); h = ys.max() - ys.min() + 1; d = int(round(h * frac)); base = O - 2
    out = np.zeros_like(a); out[d:] = a[:-d] if d else a; out[base + 1:] = 0
    row = out[base]
    for x in np.nonzero(row[:, 3] > 0)[0]: out[base, x, :3] = PAL.darker(tuple(int(v) for v in row[x, :3]), 3)
    xs2 = np.nonzero(out[base, :, 3] > 0)[0]
    if len(xs2):
        x0, x1 = xs2.min() - 3, xs2.max() + 3; cx = (x0 + x1) / 2.0; rx = (x1 - x0) / 2.0
        for y in range(base - 3, base + 1):
            for x in range(max(0, x0), min(O, x1 + 1)):
                if ((x - cx) / rx) ** 2 + ((y - base) / 3.6) ** 2 <= 1.0:
                    out[y, x, :3] = PAL.col('sand', 4 if y < base - 1 else 3); out[y, x, 3] = 255
        heap = (out[..., 3] > 0)
        for y in range(base - 4, base + 2):
            for x in range(max(0, x0 - 1), min(O, x1 + 2)):
                if 0 <= y < O and not heap[y, x] and any(0 <= y + dy < O and 0 <= x + dx < O and heap[y + dy, x + dx] and tuple(out[y + dy, x + dx, :3]) in (PAL.col('sand', 4), PAL.col('sand', 3)) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    out[y, x, :3] = PAL.col('sand', 1); out[y, x, 3] = 255
    return Image.fromarray(out, 'RGBA')


def frames_at(sid, k, fi_only=None):
    """The six field frames of every form at size k, each as rendered by the rig (O x O, feet on row O - 3)."""
    m, P_, forms, fn = family(sid); e = FIELD[sid]; wind, fel = e[2], e[3]; out = []
    O = cell_size(species_size(sid), k)
    for i, f in enumerate(forms):
        if fi_only is not None and i not in fi_only: out.append(None); continue
        fr = fn(f, P_, k); fl = fel(m, f, P_, k)
        if len(e) > 4: fl = sink(fl, e[4], O)
        sb = bottom_row(fr[0]) if sid not in FLYERS else O - 2           # where the standing frame's feet (their outline) end
        out.append([despeck(lift_to_ground(im, sb)) for im in (fr[0], fr[1], fr[wind], fr[7], fr[8], fl)])
    return out


def bottom_row(im):
    ys = np.nonzero((np.array(im)[..., 3] > 0).any(1))[0]; return int(ys.max()) if len(ys) else 0


def lift_to_ground(im, ground):
    """A pose drawn lower than the standing feet (a body dropped onto the ground) is lifted so it lies on the ground, not in it."""
    a = np.array(im); b = bottom_row(im)
    if b <= ground: return im
    d = b - ground; out = np.zeros_like(a); out[:-d] = a[d:]
    return Image.fromarray(out, 'RGBA')


def despeck(im, n=4):
    """A speck of fewer than n pixels standing apart from the body (a thin antenna's club cut off at this size) is dropped: nothing
    floats."""
    from scipy import ndimage
    a = np.array(im); op = a[..., 3] > 0; lab, k = ndimage.label(op, structure=np.ones((3, 3)))
    if k <= 1: return im
    sz = ndimage.sum(op, lab, range(1, k + 1)); big = int(np.argmax(sz)) + 1
    for i in range(1, k + 1):
        if i != big and sz[i - 1] < n: a[lab == i] = 0
    return Image.fromarray(a, 'RGBA')


def fit_k(sid):
    """The size factor that makes the standing creature its class's height, narrowed until every frame fits the cell."""
    S = species_size(sid); cls = FIELD[sid][1]
    r1 = frames_at(sid, 1.0, fi_only=(0,))[0]; b = used_box(r1[:2]); h1, w1 = b[3], b[2]
    k = TARGET[cls] / float(h1)
    k = min(k, 70.0 / w1)
    if cls != 'boss': k = min(k, 2.5)                     # a low, long creature (a skink, a beetle) is not blown up past 2.5x to reach a height
    for _ in range(12):
        r = frames_at(sid, k, fi_only=(0,))[0]; O = cell_size(S, k); ub = used_box(r)
        cx = used_box(r[:2]); dx = int(round(CW / 2.0 - (cx[0] + cx[2] / 2.0)))
        dy = CH - O if sid in FLYERS else (CH - 2) - (cx[1] + cx[3])      # the standing frames' lowest row (the outline under the feet) on row 62
        x0, y0, x1, y1 = ub[0] + dx, ub[1] + dy, ub[0] + ub[2] + dx, ub[1] + ub[3] + dy
        if x0 >= 1 and x1 <= CW - 1 and y0 >= 1: return k, dx, dy, O
        k *= 0.94
    return k, dx, dy, O


def place(im, dx, dy):
    cell = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); cell.alpha_composite(im, (0, 0)) if False else None
    a = np.array(im); h, w = a.shape[:2]; out = np.zeros((CH, CW, 4), np.uint8)
    for y in range(h):
        yy = y + dy
        if not (0 <= yy < CH): continue
        x0 = max(0, -dx); x1 = min(w, CW - dx)
        if x1 > x0: out[yy, x0 + dx:x1 + dx] = a[y, x0:x1]
    return Image.fromarray(out, 'RGBA')


def find_eye(img, f):
    """The eye in frame 0: pixels of the form's eye colour; the frontmost cluster (the creature faces right)."""
    a = np.array(img); col = PAL.col(*f['eye']) if 'eye' in f else None
    if col is None: return None
    m = (a[..., 3] > 0) & (a[..., 0] == col[0]) & (a[..., 1] == col[1]) & (a[..., 2] == col[2])
    if not m.any(): return None
    ys, xs = np.nonzero(m); i = np.argsort(-xs + ys * 0.2)[:2]
    return [int(round(xs[i].mean())), int(round(ys[i].mean()))]


def build(sid):
    """The field sheet of one species and its data entry."""
    k, dx, dy, O = fit_k(sid)
    m, P_, forms, fn = family(sid)
    rows = frames_at(sid, k)
    cells = [[place(im, dx, dy) for im in r] for r in rows]
    sheet_ = Image.new('RGBA', (CW * 6, CH * 5), (0, 0, 0, 0))
    for ri, r in enumerate(cells):
        for fi, im in enumerate(r): sheet_.alpha_composite(im, (fi * CW, ri * CH))
    box = used_box(cells[0][:2])
    eye = find_eye(cells[0][0], forms[0]) or [box[0] + int(box[2] * 0.8), box[1] + int(box[3] * 0.25)]
    hit = [box[0] + box[2] // 2, box[1] + int(box[3] * 0.45)]
    return sheet_, cells, dict(box=box, eye=eye, hit=hit), k


def save_entry(sid, ent):
    p = P('data/field.json'); d = json.load(open(p)) if os.path.exists(p) else {}
    d[sid] = ent; write_keyed(p, d)


if __name__ == '__main__':
    import sys
    ids = sys.argv[1:] or list(FIELD)
    for sid in ids:
        sh, cells, ent, k = build(sid)
        print(sid, 'k %.2f' % k, ent)
        sheet([('%d.%d' % (r, i), im) for r, row in enumerate(cells) for i, im in enumerate(row)], os.path.join(PREVIEW, 'field_%s.png' % sid), scale=4, cols=6, bg=C('desert', 5))
        sh.save(os.path.join(PREVIEW, 'raw_field_%s.png' % sid))
