"""1.29.1: what is held, seen as it points toward us or away. The player: "when facing towards or away- weapons are held so they look flat- wouldnt they look more head on?"
A strip had each weapon at 32 angles, always lying flat on the screen, so that a crossbow aimed at us was the crossbow from its side turned to point down. Now every strip has
more rows under that one, each painted afresh by the same painters (nothing is squeezed: a line stays a pixel thick, a gem round, and a barrel that points our way is open):
  all but bows    rows 1 to 3: 80%, 62% and 46% of the length seen (Looks.LEVELS; which one is worked out by HoldPose.seen)
                  2.0.0: rows 4 to 6: the same at 100%, 80% and 62%, seen along the flat, so that a sword is a thin line and an axe is the front of its head: how he holds them facing us
                  or away ("they would be held vertically instead of shown on the flat side from the front view"). THIN says how much of the width is left.
  bows            rows 5 to 9: the five steps of the draw again, with the stave upright whichever way the arrow points. From the front it is a line with an arrow coming at you.
    python3 art401_turned.py              adds the rows to every strip in assets/actors (run it after art92_people_gear.py, art110_zone_weapons.py or art220_arms.py)
    python3 art401_turned.py look [names] draws the new rows to /tmp/turned.png and installs nothing"""
import sys, os, math, numpy as np
from PIL import Image
import art92_people_gear as A, art110_zone_weapons as Z, art220_arms as R
from art92_leftover_common import P
LEVELS = [1.0, 0.80, 0.62, 0.46]; N = 32; EDGE_ON = [1.0, 0.80, 0.62]
def thin(nm):
    """How much of its width is left of a thing seen along its flat: a blade is flat, the head of an axe reaches out far, a round thing is the same from every side."""
    kind = nm.split('_')[1]; k = int(nm.split('_')[2]) if nm.startswith('wz_') else -1
    if kind in ('sword', 'dagger') or k in (0, 2): return .50
    if kind == 'greatsword': return .46
    if k == 1: return {'meadow': .30, 'forest': .30, 'swamp': .40, 'steppe': .45, 'barrens': .40, 'tundra': .34, 'coast': .36}.get(kind, .80)      # (a scythe, axes, cleavers, a glaive, an anchor; mauls are as thick as they are wide)
    if kind in ('axe', 'axes', 'pick', 'sickle') or nm in ('wz_forest_5', 'wz_meadow_5'): return .32
    return .75
def upright(ang):
    """A bow: the arrow along the aim, shorter the more it points at us or away; the stave standing, its top leaning a little out from the archer's face."""
    c, s = math.cos(ang), math.sin(ang); L = math.hypot(c, 0.5 * s); deg = math.degrees(ang) % 360.0; out = 1.0 if deg < 113.0 or deg > 293.0 else -1.0      # (the bow hand is on the right of the face toward the front and the right, on the left toward the left and the back)
    lean = math.radians(14.0) * abs(s) * out; top = np.array([math.sin(lean), -math.cos(lean)])
    return np.array([c, s]) * L, (-top if c > -0.01 else top)
# ---- 2.0.0: what is carried by a level handle, its head ahead of you: an axe, a pick, a sickle, a hatchet. A row of its own (the eighth): a column for each way the handle may point across the ground,
# the edge always down. From the front it is the end of the head, a thin upright strip with the handle going back to the hand; from behind it is past the hand. Each is the flat drawing given a thickness and turned.
def carried(nm): return nm in ('wr_axe', 'wr_pick', 'wr_sickle', 'wz_forest_5', 'wz_meadow_5') or nm.startswith('wr_axes_')
def edge_up(nm): return 1 if nm.startswith('wr_axes_') or nm == 'wz_forest_5' else -1            # which side its edge is drawn on when it points right: 1 the lower, -1 the upper (src/arsenal.gd EDGE)
def level(fig, S, ang, up):
    from art92_people_kit import Fig
    c = S // 2; sa, ca = math.sin(ang), math.cos(ang); tip = math.radians((-38.0 if sa > 0 else 12.0) * sa * sa); st, ct = math.sin(tip), math.cos(tip)      # held up a little as it comes toward us, down a little as it goes: so its head is by the hand from there, not down at the feet
    d = np.array([ca * ct, 0.5 * sa * ct + st]); b = np.array([-ca * st, -0.5 * sa * st + ct]); w = np.array([-sa, 0.5 * ca]); dd, bd, wd = sa * ct - 0.5 * st, -sa * st - 0.5 * ct, ca      # along the handle, down along the blade, through its thickness; and how much nearer to us each brings it
    ends = abs(sa) > 0.88                                                     # end on: the head is a plain upright strip, not leaning, and no wider for how long it is
    if ends: b[0] = 0.0
    wd_ = [x + 0.5 - c for y, x in zip(*np.nonzero(fig.m != '')) if y + 0.5 - c > 2.0 or y + 0.5 - c < -2.0]; mid = (min(wd_) + max(wd_)) / 2.0 if wd_ else 12.0
    Q = 4; buf = np.full((S * Q, S * Q), -1); far = np.full((S * Q, S * Q), -1e9); ys, xs = np.nonzero(fig.m != ''); sub = (np.arange(Q) + 0.5) / Q
    for k, (y, x) in enumerate(zip(ys, xs)):
        if ends and sa > 0 and x + 0.5 - c < 2.0: continue                     # (coming at us it is drawn over the hand: what the fist is closed on is left out)
        wood = str(fig.m[y, x]) in ('wood', 'wood_dark', 'bark', 'leather', 'cloth_green') or str(fig.m[y, x]).startswith('cloth'); vv = abs(y + 0.5 - c); th = 0.62 if wood else max(0.42, 0.86 - 0.07 * vv)
        u, v, t = np.meshgrid(x + sub - c, (y + sub - c) * up, np.linspace(-th, th, 7)); ux = mid + (u - mid) * 0.22 if ends and not wood else u; X = c + d[0] * ux + b[0] * v + w[0] * t; Y = c + d[1] * u + b[1] * v + w[1] * t; Dp = dd * u + bd * v + wd * t
        for i, j, q in zip(np.floor(X * Q).astype(int).ravel(), np.floor(Y * Q).astype(int).ravel(), Dp.ravel()):
            if 0 <= i < S * Q and 0 <= j < S * Q and q > far[j, i]: far[j, i] = q; buf[j, i] = k
    out = Fig(fig.ramps, S, S)
    for y in range(S):
        for x in range(S):
            cell = buf[y * Q:y * Q + Q, x * Q:x * Q + Q].ravel(); cell = cell[cell >= 0]
            if len(cell) < 7: continue
            seen = {}
            for k in cell: key = (fig.m[ys[k], xs[k]], int(fig.t[ys[k], xs[k]])); seen[key] = seen.get(key, 0) + 1
            m, t = max(seen, key=seen.get); out.put(x, y, m, t)
    return out.render()
def level_row(paint, S, up):
    A.Canvas2.CAUGHT = []; paint(0.0, 0); fig = A.Canvas2.CAUGHT[-1]; A.Canvas2.CAUGHT = None; out = Image.new('RGBA', (S * N, S))
    for i in range(N): out.alpha_composite(level(fig, S, i * 2 * math.pi / N, up), (i * S, 0))
    return out
def strips():
    """Every strip: its name, how its cell is painted, how large a cell is, how many rows it had."""
    for k in ('sword', 'greatsword', 'dagger', 'crossbow'):
        for g in range(1, 7): yield 'wr_%s_%d' % (k, g), (lambda ang, row, k=k, g=g: A.draw(k, g, ang, A.SIZES[k])), A.SIZES[k], 1
    for k in ('axe', 'pick', 'sickle'): yield 'wr_' + k, (lambda ang, row, k=k: A.draw(k, 1, ang, A.SIZES[k])), A.SIZES[k], 1
    for z in Z.ZONES:
        for k in range(4):
            if (z, k) not in R.ZONE: yield 'wz_%s_%d' % (z, k), (lambda ang, row, z=z, k=k: Z.draw(z, k, ang)), Z.SIZES[Z.KINDS[k][0]], 1
    for kd in R.KINDS:
        for g in range(1, 7): yield 'wr_%s_%d' % (kd, g), (lambda ang, row, kd=kd, g=g: R.KINDS[kd](g, ang, row)), R.CELL[kd], 5 if kd == 'bow' else 1
    for (z, i), (kd, k) in R.ZONE.items(): yield 'wz_%s_%d' % (z, i), (lambda ang, row, kd=kd, k=k: R.KINDS[kd](k, ang, row)), R.CELL[kd], 5 if kd == 'bow' else 1
def whole(paint, S, rows, w=1.0):
    out = Image.new('RGBA', (S * N, S * (rows * 2 if rows > 1 else len(LEVELS) + len(EDGE_ON))))
    for r in range(out.height // S):
        A.Canvas2.LONG = 1.0; A.Canvas2.VIEW = None; A.Canvas2.WIDE = 1.0
        if rows > 1 and r >= rows: A.Canvas2.VIEW = staticmethod(upright)
        elif rows == 1 and r < len(LEVELS): A.Canvas2.LONG = LEVELS[r]
        elif rows == 1: A.Canvas2.LONG = EDGE_ON[r - len(LEVELS)]; A.Canvas2.WIDE = w
        for i in range(N): out.alpha_composite(paint(i * 2 * math.pi / N, r % rows if rows > 1 else 0), (i * S, r * S))
    A.Canvas2.LONG = 1.0; A.Canvas2.VIEW = None; A.Canvas2.WIDE = 1.0; return out
if __name__ == '__main__':
    look = 'look' in sys.argv; want = [a for a in sys.argv[1:] if a != 'look']; out_dir = P('assets/actors'); done = []
    for nm, paint, S, rows in strips():
        if want and not any(w in nm for w in want): continue
        im = whole(paint, S, rows, thin(nm))
        if carried(nm): lv = level_row(paint, S, edge_up(nm)); im2 = Image.new('RGBA', (im.width, im.height + S)); im2.paste(im, (0, 0)); im2.paste(lv, (0, im.height)); im = im2
        if not look:
            old = Image.open(os.path.join(out_dir, nm + '.png')).convert('RGBA'); assert old.width == im.width, nm
            a = np.asarray(old)[:S * rows]; b = np.asarray(im)[:S * rows]; assert ((a != b).any(axis=2) & ((a[..., 3] > 0) | (b[..., 3] > 0))).sum() == 0, nm + ': the first rows are not what lies there: run its own painter first'
            im.save(os.path.join(out_dir, nm + '.png'))
        done.append((nm, im, S, rows))
    if not look and any(d[0] in ('wr_axe', 'wr_pick') for d in done): import art541_tools; art541_tools.hands()      # (in the metal of each grade: the same pictures in other colors)
    if look:
        Zm = 3; pics = []
        for nm, im, S, rows in done:
            R_ = list(range(im.height // S)) if rows == 1 else [0, 3, 5, 6, 8]; sh = Image.new('RGBA', (S * 8, S * len(R_)), (112, 128, 84, 255))
            for y, r in enumerate(R_):
                for q in range(8): sh.alpha_composite(im.crop((q * 4 * S, r * S, q * 4 * S + S, r * S + S)), (q * S, y * S))
            if carried(nm): lv = Image.new('RGBA', (S * 8, S), (112, 128, 84, 255)); [lv.alpha_composite(im.crop((q * 4 * S, im.height - S, q * 4 * S + S, im.height)), (q * S, 0)) for q in range(8)]; sh.paste(lv, (0, sh.height - S))
            pics.append(sh.resize((sh.width * Zm, sh.height * Zm), 0))
        W = max(p.width for p in pics); cols = 2 if len(pics) > 3 else 1; rowsh = [pics[i:i + cols] for i in range(0, len(pics), cols)]; H = sum(max(p.height for p in r) for r in rowsh); out = Image.new('RGB', (W * cols, H)); y = 0
        for r in rowsh:
            for i, p in enumerate(r): out.paste(p.convert('RGB'), (i * W, y))
            y += max(p.height for p in r)
        out.save('/tmp/turned.png'); print(out.size)
    print(len(done), 'strips')
