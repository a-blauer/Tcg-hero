"""1.13.2: the Slime King off the ground and landing: the frames his leaps are acted with (208 px cells, one row a form, as his own sheet).

 0 sinking into himself      1 crouched, flat and wide, about to spring
 2 springing: pulled up tall off the ground, still stuck to it by a neck of gel
 3 going up, a long drop with its tail below      4 at the top, round, the crown lifting off him      5 coming down: round below, drawn out above
 6 the splat: flat as a plate, the crown thrown up, gel flung out on both sides      7 still flat, the edges falling, the crown coming down
 8 drawn up tall again       9 sagging wide      10 nearly himself

python3 art_src/art232_king.py           draws the first row to /tmp/king232.png
python3 art_src/art232_king.py install   writes assets/creatures/boss_king_slime_act.png"""
import math, sys
import numpy as np
from PIL import Image
import art101_slime as A
from art170_kit2 import Fig, pal_near, ROOT
S = 208; CX = 102.0; G = 205.0
A.S = S; A.CX = CX; A.G = G


def lip(t, fr):
    """The fat lobes of jelly along his foot, lit wet on top, as art170_meadow.slime_king() lays them on his own sheet."""
    al = t[..., 3] > 0; g = int(np.where(al.any(1))[0].max()); row = np.where(al[g - 3])[0]; x0, x1 = row[0], row[-1]; w = x1 - x0
    q0 = t[int(G - 60):S - 5, int(CX - 34):int(CX + 20)]; px = np.vstack([q0[q0[..., 3] > 0][:, :3], t[int(G - 24):S - 5][t[int(G - 24):S - 5][..., 3] > 0][:, :3]])
    u, c = np.unique(px, axis=0, return_counts=True); dom = u[np.argmax(c * (u.max(1).astype(int) - u.min(1) > 20))].astype(float); un = u / np.maximum(1, np.linalg.norm(u.astype(float), axis=1))[:, None]
    u = u[(c > 40) & (un @ (dom / np.linalg.norm(dom)) > .955)]; u = u[np.argsort(u.astype(float) @ (.3, .59, .11))]; pick = lambda k: tuple(int(v) for v in u[min(len(u) - 1, int(round(k * (len(u) - 1))))])
    cols = [pick(0), pick(.3), pick(.55), pick(.8), pick(1)]; f = Fig(S); ph = fr * 1.3; n = max(7, int(w / 15)) | 1
    for i in list(range(0, n, 2)) + list(range(1, n, 2)):
        k = i / (n - 1); X = x0 - 1 + k * (w + 2); rx = 9.5 + 1.5 * math.sin(i * 2.4 + ph * .5) + (2.5 if i in (0, n - 1) else 0); ry = 5.4 + 1.5 * math.sin(i * 1.7 + ph) + (0 if i in (0, n - 1) else 1.2)
        f.ball((X, g + 1.4), rx, ry, cols, bias=-.16, cut=lambda x, y: y < .6)
        yy = min(S - 1, int(g + 4 + 1.4 - ry + 2)); xa, xb = int(X + 4 - rx * .45), int(X + 5); f.im[yy, xa:xb] = np.where(f.a[yy, xa:xb][:, None], pal_near((235, 252, 240)), f.im[yy, xa:xb])
    o = f.done(); m = o[..., 3] > 0; t[m] = o[m]; return t


def drop(up):
    """The outline of a drop of him in the air, from its lowest point round. up: he is rising, his tail below; or falling, drawn out above."""
    def f(w, h, l):
        b = G - 4                                                       # a little off the bottom of the cell: the game lifts him from here
        if up: return [(CX - 9, b), (CX - w * .50, b - h * .14), (CX - w * .86, b - h * .38), (CX - w * 1.0, b - h * .64), (CX - w * .78, b - h * .86), (CX - w * .25 + l, b - h * .99), (CX + w * .35 + l, b - h * .97),
                       (CX + w * .82 + l, b - h * .82), (CX + w * 1.0, b - h * .60), (CX + w * .88, b - h * .38), (CX + w * .52, b - h * .14), (CX + 10, b)]
        return [(CX - w * .30, b - 1), (CX - w * .80, b - h * .08), (CX - w * 1.02, b - h * .28), (CX - w * .92, b - h * .52), (CX - w * .66, b - h * .78), (CX - w * .28 + l, b - h * .97), (CX + w * .26 + l, b - h * .98),
                (CX + w * .66 + l, b - h * .80), (CX + w * .94, b - h * .54), (CX + w * 1.04, b - h * .28), (CX + w * .82, b - h * .08), (CX + w * .30, b - 1)]
    return f


def round_(w, h, l):
    b = G - 4; return [(CX - w * .30, b), (CX - w * .78, b - h * .12), (CX - w * 1.02, b - h * .40), (CX - w * .92, b - h * .70), (CX - w * .52, b - h * .94), (CX - w * .05 + l, b - h * 1.0), (CX + w * .45 + l, b - h * .95),
                       (CX + w * .92, b - h * .70), (CX + w * 1.04, b - h * .40), (CX + w * .80, b - h * .12), (CX + w * .32, b)]


def neck(C):
    """Springing: the foot he is pulling away from, spread on the ground, and the neck of gel between."""
    return C.ell(CX, G - 3, 44, 7) | C.ell(CX - 2, G - 5, 28, 9)


def flung(k):
    """The splash: tongues of gel thrown up and out at both ends, and drops off them. k: 1 at its height, falling to 0."""
    def f(C):
        m = np.zeros((S, S), bool)
        for s in (-1, 1):
            r0 = CX + s * 67
            for dx, up, r in ((0, 20, 5.5), (13, 32, 4.6), (22, 16, 4.2)):
                a = (r0 + s * dx * .5, G - 3); b = (r0 + s * (dx + 5), G - 4 - up * k); m |= C.cap(a, b, r, max(1.4, r * .42)); m |= C.ell(b[0] + s, b[1] - 1, 3.0 * (.6 + .4 * k), 3.3 * (.6 + .4 * k))
        if k > .8:
            for x, y, r in ((-93, 46, 2.6), (-84, 62, 2.0), (95, 50, 2.7), (80, 66, 1.9), (-60, 58, 1.8), (62, 54, 2.0)): m |= C.ell(CX + x, G - y, r, r + .5)
        elif k > .3:
            for x, y, r in ((-94, 24, 2.4), (97, 27, 2.4), (-86, 40, 1.8), (84, 44, 1.8)): m |= C.ell(CX + x, G - y, r, r + .5)
        return m
    return f


def trail(up):
    """Drops he leaves behind him in the air."""
    def f(C):
        m = np.zeros((S, S), bool)
        for x, y, r in (((-26, 14, 3.4), (22, 9, 2.8), (-12, 2, 2.2), (34, 22, 2.0)) if up else ((-38, 124, 3.2), (34, 130, 2.7), (-24, 142, 2.1), (46, 112, 2.0))): m |= C.ell(CX + x, G - y, r, r * 1.5)
        return m
    return f


def frames(fm):
    D = lambda **k: A.draw(fm, **k)
    F = [D(w=57, h=70, l=-3, o=.12, eyes='narrow', tilt=-.28, wob=.4), D(w=68, h=52, l=-3, o=.06, eyes='narrow', tilt=-.16, sink=9, wob=.8),
         D(w=39, h=126, l=5, o=.75, eyes='narrow', tilt=-.06, sink=9, wob=1.1, pre=neck), D(w=41, h=124, l=5, o=.55, eyes='narrow', tilt=-.04, sink=9, wob=1.4, air=drop(True), pre=trail(True)),
         D(w=52, h=88, l=2, o=.8, tilt=-.14, sink=-3, wob=.2, air=round_), D(w=48, h=112, l=0, o=1.0, tilt=-.10, sink=-9, wob=.6, air=drop(False), pre=trail(False)),
         D(w=84, h=31, l=0, o=.9, eyes='shut', tilt=.22, sink=-30, splat=True, wob=.2, pre=flung(1.0)), D(w=80, h=39, l=0, o=.4, eyes='shut', tilt=.12, sink=-12, splat=True, wob=.9, pre=flung(.45)),
         D(w=43, h=103, l=5, o=.45, tilt=-.10, sink=5, wob=1.2), D(w=60, h=66, l=-2, o=.25, tilt=-.26, sink=9, wob=.5), D(w=47, h=90, l=3, o=.24, tilt=-.20, wob=1.6)]
    return [lip(np.array(f.convert('RGBA')) if isinstance(f, Image.Image) else np.array(f), i) if i not in (3, 4, 5) else np.array(f) for i, f in enumerate(F)]


if __name__ == '__main__':
    forms = A.FORMS if 'install' in sys.argv else A.FORMS[:1]; rows = [np.hstack(frames(fm)) for fm in forms]; out = Image.fromarray(np.vstack(rows).astype(np.uint8), 'RGBA')
    if 'install' in sys.argv: out.save(ROOT + 'assets/creatures/boss_king_slime_act.png'); print('installed', out.size)
    n = 11; p = Image.new('RGBA', (S * 6, S * 2), (92, 74, 52, 255))
    for i in range(n): p.alpha_composite(out.crop((i * S, 0, i * S + S, S)), ((i % 6) * S, (i // 6) * S))
    p.save('/tmp/king232.png'); print(p.size)
