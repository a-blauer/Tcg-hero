"""1.29.1: what is held, seen as it points toward us or away. The player: "when facing towards or away- weapons are held so they look flat- wouldnt they look more head on?"
A strip had each weapon at 32 angles, always lying flat on the screen, so that a crossbow aimed at us was the crossbow from its side turned to point down. Now every strip has
more rows under that one, each painted afresh by the same painters (nothing is squeezed: a line stays a pixel thick, a gem round, and a barrel that points our way is open):
  all but bows    rows 1 to 3: 80%, 62% and 46% of the length seen (Looks.LEVELS; which one is worked out by HoldPose.seen)
  bows            rows 5 to 9: the five steps of the draw again, with the stave upright whichever way the arrow points. From the front it is a line with an arrow coming at you.
    python3 art401_turned.py              adds the rows to every strip in assets/actors (run it after art92_people_gear.py, art110_zone_weapons.py or art220_arms.py)
    python3 art401_turned.py look [names] draws the new rows to /tmp/turned.png and installs nothing"""
import sys, os, math, numpy as np
from PIL import Image
import art92_people_gear as A, art110_zone_weapons as Z, art220_arms as R
from art92_leftover_common import P
LEVELS = [1.0, 0.80, 0.62, 0.46]; N = 32
def upright(ang):
    """A bow: the arrow along the aim, shorter the more it points at us or away; the stave standing, its top leaning a little out from the archer's face."""
    c, s = math.cos(ang), math.sin(ang); L = math.hypot(c, 0.5 * s); deg = math.degrees(ang) % 360.0; out = 1.0 if deg < 113.0 or deg > 293.0 else -1.0      # (the bow hand is on the right of the face toward the front and the right, on the left toward the left and the back)
    lean = math.radians(14.0) * abs(s) * out; top = np.array([math.sin(lean), -math.cos(lean)])
    return np.array([c, s]) * L, (-top if c > -0.01 else top)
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
def whole(paint, S, rows):
    out = Image.new('RGBA', (S * N, S * (rows * 2 if rows > 1 else len(LEVELS))))
    for r in range(out.height // S):
        A.Canvas2.LONG = 1.0; A.Canvas2.VIEW = None
        if rows > 1 and r >= rows: A.Canvas2.VIEW = staticmethod(upright)
        elif rows == 1: A.Canvas2.LONG = LEVELS[r]
        for i in range(N): out.alpha_composite(paint(i * 2 * math.pi / N, r % rows if rows > 1 else 0), (i * S, r * S))
    A.Canvas2.LONG = 1.0; A.Canvas2.VIEW = None; return out
if __name__ == '__main__':
    look = 'look' in sys.argv; want = [a for a in sys.argv[1:] if a != 'look']; out_dir = P('assets/actors'); done = []
    for nm, paint, S, rows in strips():
        if want and not any(w in nm for w in want): continue
        im = whole(paint, S, rows)
        if not look:
            old = Image.open(os.path.join(out_dir, nm + '.png')).convert('RGBA'); assert old.width == im.width, nm
            a = np.asarray(old)[:S * rows]; b = np.asarray(im)[:S * rows]; assert ((a != b).any(axis=2) & ((a[..., 3] > 0) | (b[..., 3] > 0))).sum() == 0, nm + ': the first rows are not what lies there: run its own painter first'
            im.save(os.path.join(out_dir, nm + '.png'))
        done.append((nm, im, S, rows))
    if look:
        Zm = 3; pics = []
        for nm, im, S, rows in done:
            R_ = list(range(im.height // S)) if rows == 1 else [0, 3, 5, 6, 8]; sh = Image.new('RGBA', (S * 8, S * len(R_)), (112, 128, 84, 255))
            for y, r in enumerate(R_):
                for q in range(8): sh.alpha_composite(im.crop((q * 4 * S, r * S, q * 4 * S + S, r * S + S)), (q * S, y * S))
            pics.append(sh.resize((sh.width * Zm, sh.height * Zm), 0))
        W = max(p.width for p in pics); cols = 2 if len(pics) > 3 else 1; rowsh = [pics[i:i + cols] for i in range(0, len(pics), cols)]; H = sum(max(p.height for p in r) for r in rowsh); out = Image.new('RGB', (W * cols, H)); y = 0
        for r in rowsh:
            for i, p in enumerate(r): out.paste(p.convert('RGB'), (i * W, y))
            y += max(p.height for p in r)
        out.save('/tmp/turned.png'); print(out.size)
    print(len(done), 'strips')
