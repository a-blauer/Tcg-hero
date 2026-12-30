"""1.27.0: the hero up close: head and shoulders, 168 x 176, painted with the tools everybody else is painted with (art350_rivals.py, art360_parts.py). The hero's
face is the player's to choose, so what is painted here is layers, one for every choice, in key colors that the game changes to the player's own.

  python3 art390_hero.py look [part ...]   draws the choices to /tmp/hero/<part>.png (face eyes brows nose mouth marks ears hair beard outfit hat eyewear earrings)
  python3 art390_hero.py                   writes data/hero_bust.json: every layer, at two sizes (whole, and 0.42 of it, for the small pictures)

The order they are laid in, from the back: hair_back, body, hair_mid, head, ears, marks, nose, mouth, earrings, beard, hat_shade, eyes_skin, hair_front, hat, brows,
eyes, eyewear. src/hero_bust.gd does it in the game, `compose` here. A layer is what was painted on top of the ones below it (Paint.touch), as numbers: 0 nothing,
else 1 + the color's place in COLORS (a part of the look and a tone, or a fixed color).
"""
import sys, os, json, zlib, base64, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import art350_rivals as A
import art360_parts as Q
import art360_faces as FF
from art350_rivals import CX, FH, spl, poly, oval, box, stroke, grow, shrink
from art360_parts import M, P, L, flow
from art92_common import PAL, P as PATH

PARTS = ['skin', 'hair', 'eye', 'shirt', 'coat', 'scarf', 'trim', 'hat', 'lid', 'lip']      # 'lid': the line of the eyelids, dark brown or black by the hair; 'lip': dark, middle, light
SMALL = .42
BUILDS = ('a', 'f')


class Paint(A.Bust):
    """A picture that remembers which of its pixels were painted since `fresh()`."""
    def __init__(s): super().__init__(); s.touch = np.zeros((A.H, A.W), bool)
    def fresh(s): s.touch[:] = False; return s
    def part(s, m, *a, **k): m = super().part(m, *a, **k); s.touch |= m; return m
    def flat(s, m, *a, **k): m = super().flat(m, *a, **k); s.touch |= m; return m
    def tone(s, m, *a, **k): super().tone(m, *a, **k); s.touch |= m
    def px(s, x, y, ramp, t):
        super().px(x, y, ramp, t); x, y = A.to(x, y); x, y = int((x - A.OX) * A.S), int((y - A.OY) * A.S)
        if 0 <= x < A.W and 0 <= y < A.H: s.touch[y, x] = True


# ==================================================================== who is painted
FACES = {      # the lower half of the face: jaw, chin, cheeks, long (art350_rivals.head). The upper half is the same for all, so that any hair and any hat fits
 'a': {'oval': (1.0, .5, 0, 1.5), 'round': (1.12, .5, .05, .5), 'square': (2.05, -.5, .03, 2.0), 'long': (.98, 2, -.02, 6.5), 'pointed': (.62, 4.5, -.045, 2.5), 'full': (1.55, .5, .13, 2.0)},
 'f': {'oval': (.84, 1, .0, .5), 'round': (.98, .8, .05, -.6), 'square': (1.70, -.5, .015, 1.0), 'long': (.78, 2, -.015, 5.5), 'pointed': (.46, 4, -.02, .5), 'full': (1.20, 0, .10, .5)}}
# (1.29.0: a round face has round cheeks and a chin: it was cut off level just under the mouth)


def who(build, **k):
    fem = build == 'f'
    F = FF.Who(sk='@skin', hr='@hair', coat='@coat', shirt='@shirt', trim='@trim', scarf='@scarf', hat_r='@hat', band='@scarf', iris='@eye', lid='@lid', hair='bald', beard=None, hat=None, outfit='vest', neck=None, old=0, kid=False, fem=fem, s=1, v=0, turn=0,
               rnd=np.random.RandomState(7), w=30.0, jaw=1.0, chin=0.0, cheeks=0.0, long=0.0, sw=50.5 if fem else 58.0, sy=122.0, slope=10.0, nw=9.8 if fem else 12.2, weave=None, holds=False)
    F.update(k); return F


def head(F, b, shape='oval'):
    F.jaw, F.chin, F.cheeks, F.long = FACES['f' if F.fem else 'a'][shape]; A.head(b, F.sk, F.w, F.jaw, F.chin, F.cheeks, True, 74, F.long); return b


# ==================================================================== eyes. rx half as wide, up and dn how far they open, tilt how much higher the outer corner is, lid how thick the line of the lid,
# lash how far it runs out past the corner, ir the iris, fold how far over the lid the crease lies, sock how much shade lies in the socket, bag a line under the eye
EYE = {
 'f': {'round': dict(rx=5.6, up=5.0, dn=4.6, tilt=.5, lid=2.0, lash=1.6, ir=4.2, fold=3.2), 'wide': dict(rx=6.5, up=6.8, dn=5.8, tilt=.2, lid=2.0, lash=1.6, ir=5.2, fold=2.8), 'narrow': dict(rx=6.4, up=2.8, dn=2.6, tilt=1.2, lid=2.2, lash=2.2, ir=3.7, fold=2.8),
       'sleepy': dict(rx=5.9, up=1.2, dn=4.0, tilt=-.4, lid=2.3, lash=1.6, ir=4.1, fold=4.6, heavy=1), 'sharp': dict(rx=6.3, up=3.6, dn=2.8, tilt=3.2, lid=2.4, lash=4.2, ir=3.8, fold=2.8), 'gentle': dict(rx=5.9, up=4.4, dn=4.0, tilt=-2.8, lid=2.0, lash=1.0, ir=4.2, fold=3.0),
       'deep': dict(rx=5.6, up=3.4, dn=3.4, tilt=.6, lid=2.2, lash=1.2, ir=3.7, fold=2.4, sock=1), 'small': dict(rx=4.0, up=3.4, dn=3.2, tilt=.2, lid=1.8, lash=.9, ir=3.1, fold=2.8), 'lashes': dict(rx=5.9, up=5.0, dn=4.4, tilt=1.4, lid=2.8, lash=3.4, ir=4.3, fold=3.6, more=1)},
 'a': {'round': dict(rx=5.1, up=2.7, dn=2.5, tilt=.2, lid=1.4, ir=3.1, fold=3.0), 'wide': dict(rx=5.7, up=4.2, dn=3.6, tilt=.2, lid=1.5, ir=4.0, fold=2.8), 'narrow': dict(rx=5.7, up=1.3, dn=1.7, tilt=.6, lid=1.6, ir=2.6, fold=2.6),
       'sleepy': dict(rx=5.3, up=.2, dn=2.6, tilt=-.6, lid=1.8, ir=3.0, fold=4.0, heavy=1, bag=1), 'sharp': dict(rx=5.7, up=2.3, dn=1.8, tilt=2.6, lid=1.9, ir=2.9, fold=2.4), 'gentle': dict(rx=5.4, up=2.7, dn=2.5, tilt=-2.4, lid=1.5, ir=3.2, fold=3.0),
       'deep': dict(rx=5.0, up=1.8, dn=2.0, tilt=.3, lid=1.7, ir=2.7, fold=2.0, sock=1, bag=1), 'small': dict(rx=3.7, up=1.9, dn=1.9, tilt=.2, lid=1.4, ir=2.3, fold=2.6), 'lashes': dict(rx=5.2, up=2.9, dn=2.6, tilt=.9, lid=2.5, ir=3.2, fold=3.0)}}
EYES = ['round', 'wide', 'narrow', 'sleepy', 'sharp', 'gentle', 'deep', 'small', 'lashes']


def eyes(F, b, kind, shut=False):
    e = FF.Who(EYE['f' if F.fem else 'a'][kind]); dx, cy = (15.2, 82.0) if F.fem else (15.4, 83.0); f = b.face; W_, G_ = ('petal_white', 3), ('petal_white', 4)
    for sx in (-1, 1):
        cx = CX + sx * dx; X = lambda u: cx + sx * u                      # u: across the eye, from the nose outward
        t = e.tilt; rx, up, dn = e.rx, e.up, e.dn
        if shut:                                                         # a blink: the lid down, and its lashes
            y = cy + (1.6 if F.fem else 1.0); q = [(X(-rx), y - .8 + t * .1), (X(-rx * .4), y + 1.5), (X(rx * .4), y + 1.5 - t * .15), (X(rx), y - .8 - t * .5)]; b.tone(poly([(X(-rx), y), (X(-rx * .5), y - up * .8), (X(rx * .5), y - up * .8 - t * .3), (X(rx), y - t * .5), (X(0), y + 2)]) & f & b.on(F.sk), -1)
            b.flat(stroke(q, 1.9 if F.fem else 1.4), '@lid', 0)
            if F.fem: b.flat(stroke([(X(rx - .6), y - .6 - t * .4), (X(rx + 1.4 + e.lash * .7), y + .6 - t * .6)], 1.7, .9), '@lid', 0)
            continue
        top = [(X(-rx), cy + .6 + t * .12), (X(-rx * .62), cy - up * .80 + t * .10), (X(0), cy - up - t * .10), (X(rx * .64), cy - up * .82 - t * .55), (X(rx), cy + .2 - t)]
        bot = [(X(rx * .58), cy + dn * .86 - t * .45), (X(0), cy + dn), (X(-rx * .58), cy + dn * .84)]
        w = poly(top + bot)
        if e.sock: b.tone(oval(X(-.8), cy - up - 2.6, rx + 1.6, 4.2) & (A.YY < cy - up * .4) & f & b.on(F.sk), -1); b.tone(oval(X(-rx - .8), cy - 1.0, 2.0, 3.6) & f & b.on(F.sk), -1, 1)      # deep in the head: the shade of the brow lies over the lid
        if e.heavy: b.tone(poly([(X(-rx), cy + .4), (X(-rx * .6), cy - e.fold), (X(rx * .6), cy - e.fold - .4), (X(rx), cy - .4), (X(0), cy)]) & f & b.on(F.sk), -1)      # a heavy lid
        fy = cy - up - e.fold; b.line([(X(-rx * .72), fy + 1.4 + t * .1), (X(0), fy - t * .15), (X(rx * .95), fy + 1.5 - t * .8)], -1, 1.1, .7, clip=f & b.on(F.sk))
        b.tone(grow(w) & ~w & (A.YY > cy + dn * .45) & f & b.on(F.sk), -1)
        if e.bag: b.line([(X(-rx * .5), cy + dn + 2.6), (X(rx * .2), cy + dn + 3.4), (X(rx * .9), cy + dn + 2.0 - t * .3)], -1, 1.1, .7, clip=f & b.on(F.sk))
        b.flat(w, *W_); band = np.zeros_like(w); k = max(1, int(round(1.5 * A.S)))
        for i in range(1, k + 1): band |= w & ~np.roll(w, i, 0)
        b.flat(band, 'silver', 2)                                        # the shade the lid throws on the white
        ir = e.ir; iv = max(ir, (up + dn) * .59); ix, iy = cx + sx * -.25, cy + dn + .3 - iv; whole = oval(ix, iy, ir, iv); i = whole & w      # the iris stands on the lower lid and goes in under the upper one: with white all round it an eye stares
        b.flat(i, '@eye', 2); b.flat(i & (A.YY < iy - iv * .22), '@eye', 1); b.flat(i & (A.YY > iy + iv * .40), '@eye', 3); b.flat(i & ~shrink(whole), '@eye', 0); b.flat(oval(ix, iy, ir * .42, iv * .46) & w, 'ink', 0)
        if A.S > .8:                                                     # the light in it: on the same side of both eyes
            gx, gy = int(round(ix)) - (3 if ir > 3.4 else 2), max(int(round(iy - iv * .55)), int(math.ceil(cy - up)) + (1 if ir > 3.4 else 0)); g = 2 if ir > 3.4 else 1
            b.flat(box(gx, gy, gx + g, gy + 2) & w, *G_)
            if ir > 3.4: b.flat(box(int(round(ix + 1)), int(round(iy + iv * .45)), int(round(ix + 2)), int(round(iy + iv * .45)) + 1) & i, *G_)
        elif F.fem: b.px(ix - 1.2, iy - 1.6, *G_)
        n = max(1, int(round(e.lid * A.S))); lid = np.zeros_like(w); u = w
        for q in range(1, n + 1): lid |= np.roll(w, -q, 0)
        side = (A.XX - cx) * sx; lid = lid & ~w & f & (A.YY < cy + 1.5); b.flat(lid, '@lid', 0)
        ends = stroke([top[0], top[1]], 1.0 * max(1, e.lid * .5)) | stroke([top[3], top[4]], 1.1 * max(1, e.lid * .6)); b.flat(ends & ~shrink(w) & f, '@lid', 0)
        if F.fem and e.lash: x0, y0 = top[4]; ln = e.lash if A.S > .8 else min(e.lash, 1.8); b.flat(stroke([(x0 - sx * .6, y0 - .2), (x0 + sx * (1.0 + ln * .62), y0 - .8 - ln * (.42 + t * .06))], max(1.5, e.lid * .85), .9), '@lid', 0)
        if e.more and A.S > .8:                                          # long lashes, three to an eye
            for a, ln in ((.34, 3.0), (.74, 3.6)): x0, y0 = X(rx * a), cy - up * (1.0 - a * a * .5) - t * .5 * a - 1.4; b.flat(stroke([(x0, y0), (x0 + sx * ln * .62, y0 - ln * .80)], 1.4, .8) & (b.r >= 0), '@lid', 0)


# ==================================================================== brows: how wide, the inner end lower (stern) or higher (worried), how arched, how thick, which tone
BROW = {'f': {'natural': (6.8, 0, 2.0, 2.4), 'thin': (7.0, .2, 2.6, 1.4), 'thick': (7.2, 0, 1.8, 4.2), 'straight': (7.2, .4, -.3, 2.6), 'arched': (7.0, 1.4, 4.4, 2.2), 'stern': (7.0, 4.2, .4, 2.8), 'worried': (6.8, -3.4, .8, 2.4)},
        'a': {'natural': (7.0, .2, 1.2, 3.4), 'thin': (7.0, .2, 1.4, 1.8), 'thick': (7.8, .2, 1.2, 5.6), 'straight': (7.6, .6, -.6, 3.4), 'arched': (7.2, 1.6, 3.8, 3.0), 'stern': (7.2, 4.6, .2, 4.0), 'worried': (7.0, -3.4, .6, 3.2)}}
BROWS = ['natural', 'thin', 'thick', 'straight', 'arched', 'stern', 'worried']


def brows(F, b, kind):
    w, tilt, arch, thick = BROW['f' if F.fem else 'a'][kind]; y = 70.6 if F.fem else 73.4
    for sx in (-1, 1): A.brow(b, CX + sx * 15.8, y, '@hair', w, tilt, arch, thick, 1)
    if kind == 'thick':                                                  # a few hairs of it
        for sx in (-1, 1): [b.line([(CX + sx * (10 + k * 3.4), y + 1.2), (CX + sx * (11.4 + k * 3.4), y - 1.4)], -1, 1.0, .7, clip=b.on('@hair')) for k in range(3)]


# ==================================================================== nose and mouth
NOSES = ['button', 'small', 'straight', 'long', 'broad', 'hooked', 'upturned']
MOUTHS = ['smile', 'calm', 'smirk', 'full', 'small', 'grin', 'frown']


def nose(F, b, kind):
    x, y, sk = CX, 92.0, '@skin'; f = b.face; big = 1.0 if F.fem else 1.22
    if kind == 'small': b.tone(oval(x + .8, y + .6, 2.4 * big, 1.5) & f, -1); return
    if kind == 'button': A.nose(b, x, y, big); return
    if kind == 'straight': b.line([(x + 2.6 * big, y - 13), (x + 2.8 * big, y - 6), (x + 3.0 * big, y - 2)], -1, 1.3, 1.1, clip=f); A.nose(b, x, y + .4, big * .98); return
    if kind == 'long': b.line([(x - 2.8 * big, y - 15), (x - 2.2 * big, y - 7), (x - 3.4 * big, y)], -1, 1.3, 1.1, clip=f); b.line([(x + 2.4 * big, y - 14), (x + 2.2 * big, y - 4)], -1, 1.1, .8, clip=f); A.nose(b, x, y + 2.6, big * 1.08); return
    if kind == 'broad':
        A.nose(b, x, y + .4, big * 1.2); [b.tone(oval(x + sx * 6.0 * big, y + 1.0, 2.7 * big, 2.3 * big) & f & ~oval(x + sx * 5.2 * big, y - .2, 2.2 * big, 1.9 * big), -1) for sx in (-1, 1)]; b.dots([(x - 3 * big, y + 3.4), (x + 3 * big, y + 3.4)], sk, 0); return
    if kind == 'hooked':
        b.line([(x + 1.2, y - 15), (x + 4.4 * big, y - 8.5), (x + 3.4 * big, y - 2)], -1, 1.7, 1.3, clip=f); b.tone(oval(x - .2, y - 8.5, 1.7, 3.4) & f, 1); A.nose(b, x + .4, y + 2.4, big * 1.08); b.line([(x - 3.4 * big, y + 4.4), (x + .4, y + 6.2), (x + 3.6 * big, y + 4.2)], -1, 1.3, 1.0, clip=f); return
    A.nose(b, x, y - 1.2, big * .92); b.dots([(x - 2, y + 1.4), (x - 1, y + 1.8), (x + 2, y + 1.4), (x + 1, y + 1.8)], sk, 0); b.line([(x + 2.4, y - 9), (x + 1.8, y - 4)], -1, 1.1, .7, clip=f)      # upturned


def mouth(F, b, kind):
    x, y, f = CX, 101.6 if F.fem else 102.4, b.face; w = 8.6 if F.fem else 9.6; sk = '@skin'; YY = A.YY
    under = lambda d=5.0, k=2.8: b.tone(stroke([(x - k, y + d), (x + k, y + d)], 1.3) & f, -1)
    dimple = lambda q, d=-1.2: [b.tone(oval(x + sx * (q + 1.3), y + d, 1.1, 1.2) & f, -1) for sx in (-1, 1)]
    if kind == 'smile':
        b.flat(stroke([(x - w * .80, y - 1.0), (x - w * .38, y + 1.3), (x + w * .38, y + 1.3), (x + w * .80, y - 1.0)], 1.6) & f, sk, 0); under(); dimple(w * .80)
        if F.fem: b.flat(stroke([(x - w * .46, y + 2.7), (x, y + 3.5), (x + w * .46, y + 2.7)], 1.6, .9) & f, '@lip', 1)
    elif kind == 'calm':
        b.flat(stroke([(x - w * .62, y + .6), (x, y + .2), (x + w * .62, y + .6)], 1.6) & f, sk, 0); under(4.8)
        if F.fem: b.flat(stroke([(x - w * .40, y + 2.3), (x, y + 2.9), (x + w * .40, y + 2.3)], 1.6, .9) & f, '@lip', 1)
    elif kind == 'smirk':
        b.flat(stroke([(x - w * .66, y + 1.7), (x + w * .1, y + 1.8), (x + w * .66, y - .4), (x + w * .92, y - 2.6)], 1.8, 1.3) & f, sk, 0); b.tone(oval(x + w * .92 + 1.7, y - 3.0, 1.4, 2.0) & f, -1); under(5.4)
        if F.fem: b.flat(stroke([(x - w * .40, y + 3.3), (x + w * .1, y + 3.6), (x + w * .44, y + 2.2)], 1.6, .9) & f, '@lip', 1)
    elif kind == 'full':
        u = poly([(x - w * .80, y + .8), (x - w * .32, y - 2.4), (x, y - 1.1), (x + w * .32, y - 2.4), (x + w * .80, y + .8), (x, y + 1.7)]) & f; l = poly([(x - w * .68, y + 1.2), (x, y + 1.8), (x + w * .68, y + 1.2), (x + w * .30, y + 5.2), (x, y + 5.8), (x - w * .30, y + 5.2)]) & f
        if F.fem: b.flat(u, '@lip', 0); b.flat(l, '@lip', 1); b.flat(oval(x - 1.8, y + 3.2, 2.0, .9) & l, '@lip', 2)
        else: b.flat(u, sk, 1); b.flat(l, sk, 1); b.flat(oval(x - 1.6, y + 3.0, 3.0, 1.0) & l, sk, 2)
        b.flat(stroke([(x - w * .86, y + .4), (x - w * .3, y + 1.4), (x + w * .3, y + 1.4), (x + w * .86, y + .4)], 1.3) & f, sk, 0); b.tone(stroke([(x - 3, y + 7.6), (x + 3, y + 7.6)], 1.2) & f, -1)
    elif kind == 'small':
        b.flat(stroke([(x - w * .30, y + .2), (x, y + 1.2), (x + w * .30, y + .2)], 1.6) & f, sk, 0); under(4.6, 1.8)
        if F.fem: b.flat(stroke([(x - 1.6, y + 2.9), (x + 1.6, y + 2.9)], 1.5) & f, '@lip', 1)
    elif kind == 'grin':                                                 # a small open smile: a line of teeth, no more
        m = poly([(x - w * .74, y - 1.0), (x - w * .34, y + .2), (x + w * .34, y + .2), (x + w * .74, y - 1.0), (x + w * .48, y + 2.6), (x, y + 3.6), (x - w * .48, y + 2.6)]) & f
        b.flat(grow(m) & f, sk, 0); b.flat(m, 'petal_white', 3); b.flat(m & (YY > y + 2.4), 'berry', 1); under(6.8); dimple(w * .74 + .6, -1.6)
    else: b.flat(stroke([(x - w * .66, y + 2.4), (x - w * .3, y + .6), (x + w * .3, y + .6), (x + w * .66, y + 2.4)], 1.6) & f, sk, 0); under(5.4); F.fem and b.flat(stroke([(x - w * .30, y + 2.7), (x + w * .30, y + 2.7)], 1.5) & f, '@lip', 1)      # frown


# ==================================================================== what else is on a face
MARKS = ['plain', 'rosy', 'freckles', 'mole', 'scar', 'nosescar', 'lines', 'paint', 'bandage']


def marks(F, b, kind):
    f, sk = b.face, '@skin'
    if kind == 'rosy':
        for sx in (-1, 1): m = oval(CX + sx * 21, 92.6, 5.4, 2.8) & f; b.flat(m & ((A.XX.astype(int) + A.YY.astype(int)) % 2 == 0) if A.S > .8 else m, sk, 5)
    elif kind == 'freckles':
        for sx in (-1, 1): b.dots([(CX + sx * x, y) for x, y in ((10, 90.5), (13.5, 93), (17, 90.8), (20.5, 93.4), (23.5, 90.6), (15.4, 96), (21, 96.4), (11.4, 95.2), (25, 94.2), (18, 98), (8.2, 93.4))], sk, 1); b.dots([(CX + sx * x + 1, y) for x, y in ((13.5, 93), (20.5, 93.4))], sk, 1)
        b.dots([(CX - 4, 88), (CX + 4, 87.6), (CX, 85.6), (CX - 7, 85.4), (CX + 7, 85)], sk, 1)
    elif kind == 'mole': b.flat(box(CX + 13, 98, CX + 15, 100) if A.S > .8 else oval(CX + 14, 99, 1.3, 1.3), 'ink', 1); b.dots([(CX + 15, 100), (CX + 13, 100)] if A.S > .8 else [], sk, 1)
    elif kind == 'scar':                                                 # down through the brow and the cheek under it
        for q in ([(CX + 18.6, 61), (CX + 17.0, 69), (CX + 17.2, 75)], [(CX + 17.0, 89.6), (CX + 15.8, 95), (CX + 17.4, 102)]): b.flat(stroke(q, 3.4, 2.4) & f, sk, 4); b.flat(stroke([(x + 1.3, y) for x, y in q], 1.4) & f, sk, 0)
    elif kind == 'nosescar':
        q = [(CX - 12, 87.4), (CX - 3, 85.6), (CX + 5, 86.4), (CX + 13, 84.8)]; b.flat(stroke(q, 2.6, 2.2) & f, sk, 4); b.flat(stroke([(x, y + 1.6) for x, y in q], 1.3) & f, sk, 0)
        for x in (-7, 0, 7): b.flat(stroke([(CX + x - .4, 83), (CX + x + .6, 89.4)], 1.2) & f, sk, 0)
    elif kind == 'lines':                                                # somebody who has seen a few years
        for sx in (-1, 1): A.lines(b, [[(CX + sx * 23, 84.6), (CX + sx * 27.4, 86.6)], [(CX + sx * 23, 88), (CX + sx * 26.8, 90.6)]], -1, 1.6); A.lines(b, [[(CX + sx * 9.6, 94.4), (CX + sx * 13.6, 101.6)]], -1, 1.9); b.line([(CX + sx * 10, 91.2), (CX + sx * 15, 92.8), (CX + sx * 20, 91.2)], -1, 1.3, .8, clip=f)
        A.lines(b, [[(CX - 12, 62), (CX, 60.4), (CX + 12, 62)], [(CX - 9, 66), (CX, 64.4), (CX + 9, 66)]], -1, 1.6)
    elif kind == 'paint':                                                # two stripes on each cheek, in the color of the scarf
        for sx in (-1, 1):
            for k in range(2): q = [(CX + sx * (13 + k), 91 + k * 5), (CX + sx * (28 - k * 2), 88.6 + k * 5)]; b.flat(stroke(q, 2.8, 2.2) & f, '@scarf', 2 if sx < 0 else 1)
    elif kind == 'bandage':
        m = stroke([(CX + 11, 95.4), (CX + 24, 90.6)], 6.4, 6.4) & f; b.flat(m, 'fur_cream', 3); b.flat(m & ~shrink(m), 'fur_cream', 1); b.flat(oval(CX + 17.5, 93, 3.0, 2.7), 'fur_cream', 2); b.dots([(CX + 13, 94.4), (CX + 14, 96), (CX + 21, 91), (CX + 22.4, 92.6)], 'fur_cream', 1)


EARS = ['round', 'pointed']
EARRINGS = ['none', 'stud', 'hoop', 'drop']


def ears(F, b, kind):
    """Pointed ones are laid under the head, over the round ones."""
    if kind != 'pointed': return
    for sx in (-1, 1):
        b.part(poly([(CX + sx * 27, 74), (CX + sx * 35, 71.5), (CX + sx * 49, 61.5), (CX + sx * 43, 78), (CX + sx * 35, 90), (CX + sx * 28, 92)]), '@skin', (CX - 8, 70), (52, 44)); b.line([(CX + sx * 43.6, 68), (CX + sx * 37, 75.4), (CX + sx * 33, 84)], -1, 2.0, 1.0)


def earrings(F, b, kind):
    for sx in (-1, 1):
        x, y = CX + sx * 32.6, 91.6
        if kind == 'stud': b.part(oval(x, y, 2.5, 2.5), '@trim', amb=.5)
        elif kind == 'hoop': r = oval(x, y + 6, 6.2, 7.2) & ~oval(x, y + 6, 4.0, 5.0); b.flat(r, '@trim', 2); b.flat(r & (A.XX < x - 1) & (A.YY < y + 7), '@trim', 4); b.flat(r & (A.YY > y + 9), '@trim', 1)
        elif kind == 'drop': b.flat(stroke([(x, y - 1), (x, y + 4)], 1.6), '@trim', 3); b.part(poly([(x, y + 2.6), (x + 3.6, y + 9), (x, y + 13.4), (x - 3.6, y + 9)]), '@scarf', amb=.5); b.px(x - 1, y + 7, 'petal_white', 4)


# ==================================================================== hair. Most of it is everybody's (art360_parts.HAIR); six cuts that came out like their neighbors have a drawing of their own here
HAIRS = ['short', 'crew', 'buzz', 'sidepart', 'tousled', 'messy', 'spiky', 'slick', 'undercut', 'quiff', 'swept', 'flattop', 'crest', 'topknot', 'receding', 'curtains', 'mullet', 'shaggy', 'lowpony',
         'pony', 'long', 'wavy', 'bob', 'bun', 'buns', 'braid', 'pigtails', 'twin', 'curly', 'afro', 'locs', 'bald']
HAIR_V = {'short': 1, 'sidepart': 0, 'messy': 1, 'spiky': 0, 'swept': 1, 'quiff': 0, 'long': 0, 'wavy': 0, 'bob': 0, 'bun': 0, 'braid': 0, 'pony': 0, 'twin': 0, 'pigtails': 0, 'crest': 0, 'lowpony': 0, 'curly': 0, 'afro': 0, 'locs': 0, 'crew': 0, 'flattop': 0}
OWN = {}


def own(name):
    def f(fn): OWN[name] = fn; return fn
    return f


@own('buzz')
def h_buzz(F, b, when):
    """Clipped to the skin: the head's own shape, a haze of hair over it."""
    if when != 'front': return
    c = P(F, b, Q.SKULL + [(28.5, 80), (27.5, 66), (22, 57), (9, 52.5), (-9, 52.5), (-22, 57), (-27.5, 66), (-28.5, 80)], '@skin', 1, c=(CX - 10, 46), r=(F.w + 14, 42), amb=.30, rim=False)
    g = (A.XX.astype(int) + A.YY.astype(int) * 2) % 4 if A.S > .8 else (A.XX * A.S).astype(int) + (A.YY * A.S).astype(int)
    lit = oval(CX - 9, 44, 19, 9.5, -.25); dim = (A.XX - CX) * .9 + (A.YY - 50) > 13
    b.flat(c, '@hair', 2); b.flat(c & lit, '@hair', 3); b.flat(c & dim, '@hair', 1); b.flat(c & (g == 1) & ~lit & ~dim, '@hair', 3); b.flat(c & (g == 1) & dim, '@hair', 2); b.flat(c & (g == 3) & ~dim, '@skin', 1); b.flat(c & ~shrink(c) & ~shrink(b.r >= 0), '@hair', 0)


@own('tousled')
def h_tousled(F, b, when):
    """Blown over to one side, and never combed back."""
    if when != 'front': return
    Q.cap(F, b, [(28, 82), (27, 68), (21, 60), (6, 56), (-9, 56), (-21, 60), (-27, 68), (-28, 82)], 1.5, 3)
    for q, w in (([(-14, 40), (0, 20), (22, 18), (36, 11)], 16), ([(-4, 38), (16, 22), (34, 25), (47, 21)], 16), ([(8, 42), (26, 33), (40, 40), (51, 39)], 15), ([(16, 48), (32, 48), (39, 58), (47, 61)], 13),
                 ([(-14, 36), (-29, 44), (-32, 60), (-27, 75)], 13), ([(18, 46), (31, 56), (31, 68), (35, 78)], 11),
                 ([(-8, 34), (14, 40), (27, 52), (36, 66)], 16), ([(-14, 35), (4, 43), (16, 54), (23, 69)], 16), ([(-18, 37), (-6, 47), (3, 57), (8, 69)], 15), ([(-22, 41), (-19, 52), (-11, 60), (-7, 70)], 13)): L(F, b, q, w, 2)


def tufts(F, b, up, end):
    """A head of hair standing up in tufts, and a fringe of points."""
    Q.cap(F, b, [(28, 84), (26, 70), (18, 61), (4, 58), (-9, 58), (-20, 61), (-26, 70), (-28, 84)], 2, 3)
    for i, (x0, y0, x1, y1) in enumerate(up): L(F, b, [(x0 * .55, y0 + 9), (x0 * .92 + (2 if i % 2 else -1), (y0 + y1) / 2 + 3), (x1, y1)], 18, end)
    for sx in (-1, 1): L(F, b, [(24, 44), (33, 56), (33, 68), (37, 76)], 13, 2, sx); L(F, b, [(24, 50), (30, 64), (28, 80)], 10, 2, sx)
    for q, w in (([(16, 38), (23, 50), (24, 67)], 13), ([(-16, 38), (-22, 50), (-23, 68)], 13), ([(7, 36), (11, 50), (14, 65)], 14), ([(-8, 36), (-7, 50), (-12, 66)], 14), ([(-1, 35), (4, 50), (1, 68)], 13)): L(F, b, q, w, 2)


@own('messy')
def h_messy(F, b, when):
    """Up in all directions, as if just out of bed."""
    if when == 'front': tufts(F, b, ((-31, 46, -40, 36), (-24, 38, -33, 24), (-11, 33, -17, 17), (4, 33, 2, 18), (15, 35, 21, 17), (26, 41, 36, 27), (32, 50, 43, 41)), 5.0)


@own('spiky')
def h_spiky(F, b, when):
    """Long points, stiff with wax."""
    if when == 'front': tufts(F, b, ((-31, 48, -47, 36), (-25, 39, -38, 17), (-12, 33, -20, 4), (3, 32, 2, 1), (16, 34, 24, 5), (27, 40, 41, 18), (32, 49, 48, 37)), 2.0)


@own('shaggy')
def h_shaggy(F, b, when):
    """Layers down to the jaw, a ragged fringe over the brows."""
    if when == 'back':
        P(F, b, [(-30, 44), (-39, 62), (-41, 84), (-38, 104), (-28, 112), (-14, 106), (14, 106), (28, 112), (38, 104), (41, 84), (39, 62), (30, 44)], '@hair', 1, c=(CX - 14, 66), r=(56, 60), amb=.22); return
    if when != 'front': return
    Q.cap(F, b, [(29, 88), (27, 72), (20, 63), (4, 59), (-10, 59), (-21, 63), (-27, 72), (-29, 88)], 3, 4)
    for sx in (-1, 1):
        for q, w in (([(22, 44), (37, 60), (40, 80), (45, 96)], 15), ([(26, 52), (38, 78), (36, 98), (39, 112)], 13), ([(24, 56), (33, 76), (30, 94), (25, 106)], 11)): L(F, b, q, w, 1.6, sx)
    for q, w in (([(20, 38), (27, 52), (25, 71)], 12), ([(10, 36), (16, 52), (17, 73)], 13), ([(0, 36), (5, 52), (7, 70)], 13), ([(-9, 36), (-6, 52), (-4, 74)], 13), ([(-17, 38), (-16, 54), (-15, 70)], 12), ([(-23, 42), (-26, 56), (-25, 74)], 11)): L(F, b, q, w, 1.6)
    Q.crown(F, b, 47)


@own('receding')
def h_receding(F, b, when):
    """Bare on top; what is left lies round the sides and the back."""
    if when != 'front': return
    b.tone(oval(CX - 9, 48, 10, 5, -.3) & b.face, 1); b.tone(oval(CX - 12, 46.6, 3.8, 1.9, -.3) & b.face, 1)
    for sx in (-1, 1):
        m = P(F, b, [(20, 44), (28, 47), (34.5, 58), (35.5, 74), (33, 90), (28, 88), (28.6, 74), (26, 62), (21, 54)], '@hair', sx, amb=.34); flow(F, b, m, [[(24, 48), (30, 60), (31, 82)], [(29, 52), (33, 66), (32, 84)]], -1, 1.3, .7, sx)
        for q, w in (([(22, 48), (29, 58), (30, 74)], 8), ([(27, 60), (34, 72), (32, 92)], 9)): L(F, b, q, w, 2, sx)
    for q in ([(-20, 45), (-8, 39), (6, 39)], [(-16, 48), (-2, 43), (12, 44)], [(20, 45), (10, 40), (0, 38)]): b.flat(stroke(M(F, q, 1), 1.3, .8) & b.face, '@hair', 2)      # a few combed over it


@own('curtains')
def h_curtains(F, b, when):
    """Parted in the middle, a curtain to each cheek."""
    if when == 'back': P(F, b, [(-29, 46), (-36, 62), (-37, 82), (-32, 98), (32, 98), (37, 82), (36, 62), (29, 46)], '@hair', 1, c=(CX - 14, 62), r=(52, 54), amb=.2); return
    if when != 'front': return
    Q.cap(F, b, [(30, 84), (28, 70), (21, 57), (6, 50), (0, 42), (-6, 50), (-21, 57), (-28, 70), (-30, 84)], 2, 3)
    for sx in (-1, 1):
        for q, w in (([(1, 36), (17, 36), (32, 52), (36, 74), (30, 95)], 17), ([(1, 39), (13, 43), (26, 58), (30, 76), (25, 90)], 13), ([(1, 42), (9, 50), (19, 62), (24, 74)], 9)): L(F, b, q, w, 2.6, sx)


@own('mullet')
def h_mullet(F, b, when):
    """Short in front and at the sides, long down the back."""
    if when == 'back':
        P(F, b, [(-26, 60), (-34, 84), (-37, 110), (-33, 132), (-20, 140), (20, 140), (33, 132), (37, 110), (34, 84), (26, 60)], '@hair', 1, c=(CX - 14, 84), r=(52, 70), amb=.2)
        for sx in (-1, 1):
            for q, w in (([(22, 70), (33, 92), (36, 114), (44, 128)], 13), ([(16, 74), (26, 100), (28, 120), (34, 136)], 14)): L(F, b, q, w, 2, sx)
        return
    if when != 'front': return
    Q.cap(F, b, [(28, 82), (26, 68), (19, 59), (6, 55), (-9, 55), (-20, 59), (-26, 68), (-28, 82)], 1.5, 3)
    for q, w in (([(-24, 60), (-30, 46), (-24, 34)], 12), ([(26, 60), (32, 46), (26, 34)], 12), ([(-15, 58), (-18, 42), (-11, 27)], 14), ([(-5, 57), (-7, 40), (1, 23)], 15), ([(5, 57), (6, 40), (12, 24)], 15), ([(16, 58), (18, 42), (22, 30)], 14)): L(F, b, q, w, 4)
    for x in (-19, -9, 1, 11, 20): L(F, b, [(x * .9, 45), (x * 1.0, 53), (x * 1.06 + 2, 64)], 11, 2.4)
    for sx in (-1, 1): L(F, b, [(25, 52), (31, 64), (29, 80)], 9, 2, sx)


def hair(F, b, style, when):
    if style == 'bald' and when != 'front': return
    F.hair, F.v = style, HAIR_V.get(style, 0)
    OWN.get(style, Q.HAIR[style])(F, b, when)
    F.v = 0


BEARDS = ['none', 'stubble', 'moustache', 'goatee', 'short', 'chops', 'full', 'long']


def beard(F, b, style):
    F.beard, F.v = style, {'moustache': 1, 'goatee': 0, 'short': 0, 'full': 1, 'long': 0}.get(style, 0)
    if style == 'moustache': Q.lip(F, b, 3.5, 6)
    Q.BEARDS[style](F, b); F.v = 0


# ==================================================================== clothes
OUTFITS = ['vest', 'tunic', 'coat', 'jerkin', 'apron', 'robe', 'dress']
OUTFIT_V = {'vest': 1, 'tunic': 0, 'coat': 0, 'apron': 0, 'robe': 0, 'dress': 0}
NO_SCARF = ('dress', 'robe')


def jerkin(F, b):
    """Leather, laced up the front, with nothing on the arms."""
    y, w = F.sy, F.sw
    for sx in (-1, 1):
        m = b.part(stroke([(CX + sx * w * .70, y + 13), (CX + sx * w * .84, y + 26), (CX + sx * w * .86, y + 40), (CX + sx * w * .84, FH + 8)], 21.0, 15.0), '@skin', (CX + sx * w * .80 - 5, y + 26), (20, 44), amb=.30); b.line([(CX + sx * w * .74, y + 33), (CX + sx * w * .88, y + 36)], -1, 1.4, .7, clip=shrink(m))
    tr = b.part(poly([(CX - 13, y - 5), (CX - 30, y), (CX - w * .74, y + 5), (CX - w * .80, y + 16), (CX - w * .66, y + 28), (CX - w * .64, FH + 8), (CX + w * .64, FH + 8), (CX + w * .66, y + 28), (CX + w * .80, y + 16), (CX + w * .74, y + 5), (CX + 30, y), (CX + 13, y - 5)]), '@coat', (CX - 18, y + 16), (w + 18, 70), amb=.32)
    b.part(poly([(CX - 9, y - 6), (CX + 9, y - 6), (CX + 6, FH + 4), (CX - 6, FH + 4)], False), '@shirt', (CX - 6, y + 8), (22, 54), amb=.34)
    for sx in (-1, 1): q = [(CX + sx * 10.5, y - 5), (CX + sx * 8, y + 16), (CX + sx * 7, FH + 2)]; b.part(stroke(q, 4.6), '@coat', (CX - 12, y + 10), (40, 60), amb=.46); flow(F, b, tr, [[(w * .74, y + 7), (w * .70, y + 16), (w * .62, y + 27)]], -1, 1.6, 1.0, sx); flow(F, b, tr, [[(w * .67, y + 8), (w * .62, y + 18), (w * .55, y + 28)]], 1, 1.2, .8, sx)
    for k in range(5): yy = y + 9 + k * 9; b.flat(stroke([(CX - 8.4, yy), (CX + 8, yy + 5)], 1.7), 'fur_cream', 3); b.flat(stroke([(CX + 8.4, yy), (CX - 8, yy + 5)], 1.7), 'fur_cream', 2)
    return tr


def body(F, b, outfit):
    F.outfit, F.v = outfit, OUTFIT_V.get(outfit, 0)
    A.neck(b, F.sk, F.nw, 98, F.sy + 4)
    if outfit == 'jerkin': jerkin(F, b)
    else: Q.OUTFITS[outfit](F, b)
    if outfit not in NO_SCARF: F.v = 1; Q.NECKS['scarf'](F, b)
    if outfit != 'dress' and outfit != 'jerkin': Q.gaps(F, b)
    F.v = 0


# ==================================================================== hats and what is worn over the eyes
HATS = ['none', 'cap', 'straw', 'bandana', 'hood', 'beanie', 'beret', 'headscarf', 'wizard', 'drover', 'wrap', 'mushroom', 'circlet']
HAT_V = {'cap': 0, 'bandana': 0, 'beanie': 0, 'beret': 1, 'headscarf': 0}


def hat(F, b, name):
    F.hat, F.v, F.band = name, HAT_V.get(name, 0), '@trim'
    Q.HATS[name](F, b); F.v = 0


def opening(name):
    """What a hood or a headscarf leaves open for the hair in front."""
    F = who('a'); return poly(M(F, [(20, 108), (30, 92), (31, 68), (24, 50), (0, 42), (-24, 50), (-31, 68), (-30, 92), (-20, 108)], 1))


EYEWEAR = ['none', 'glasses', 'specs', 'shades', 'patch', 'monocle']


def eyewear(F, b, name):
    y, dx = (82.0, 15.2) if F.fem else (83.0, 15.4)
    if name == 'glasses': Q.glasses(F, b, 'brass', y, dx, 0)
    elif name == 'specs': Q.glasses(F, b, 'wood_dark', y, dx, 1)
    elif name == 'shades': Q.glasses(F, b, 'cloth_black', y, dx, 3)
    elif name == 'patch':                                                # over the eye on our right, its strap round the head
        hull = b.r >= 0; b.part(stroke([(CX - 33, 62), (CX - 8, 68), (CX + 10, 74)], 3.0) & hull, 'wood_dark', amb=.34); b.part(stroke([(CX + 22, 76), (CX + 34, 72)], 3.0) & hull, 'wood_dark', amb=.34)
        m = b.part(poly([(CX + 5.5, 74), (CX + 15.4, 72.4), (CX + 26, 74.5), (CX + 26, 84), (CX + 20, 91), (CX + 12, 91), (CX + 6, 84)]), 'wood_dark', (CX + 12, 78), (15, 14), amb=.36); b.line([(CX + 8, 76.6), (CX + 15.6, 75), (CX + 23.6, 77)], 1, 1.1, .8, clip=shrink(m)); b.line([(CX + 9, 84), (CX + 14, 88.6), (CX + 20, 88)], -1, 1.0, .7, clip=shrink(m))
    elif name == 'monocle':
        x = CX + dx; m = oval(x, y, 10.0, 9.8); e = m & ~shrink(m, max(1, int(round(1.4 * A.S)))); b.flat(e, 'gold', 3); b.flat(e & (A.YY > y + 3), 'gold', 2); b.flat(e & (A.XX < x - 3) & (A.YY < y - 2), 'gold', 4)
        if A.S > .8: b.flat(stroke([(x - 5, y + 3), (x - 2.4, y - 1)], 1.2) & shrink(m, 2) & b.on('@skin'), 'petal_white', 4)
        q = spl([(x + 9, y + 4), (x + 14, y + 16), (x + 11, y + 30), (x + 16, y + 41)], False, 9); [b.px(u, v, 'gold', 3 if i % 2 else 1) for i, (u, v) in enumerate(q)]


# ==================================================================== the layers
def canvas(small):
    if small: A.canvas(SMALL, 0, 0, 71, 74)
    else: A.canvas()


def base(build, shape='oval', with_body=True, with_head=True):
    """A bare hero to paint the next layer on: whatever is painted after this is that layer."""
    F = who(build); b = Paint()
    if with_body: A.neck(b, F.sk, F.nw, 98, F.sy + 4); A.shoulders(b, '@coat', F.sw, F.sy, F.slope)
    if with_head: head(F, b, shape)
    return F, b.fresh()


def layers(build, small):
    """name -> (ramps, tones, names of the ramps, mask) of every layer of one build."""
    canvas(small); out = {}
    def keep(name, b, only=None):
        m = b.touch & (b.r >= 0); r = np.array([b.names[i] if i >= 0 else '' for i in range(-1, len(b.names))], object)[b.r + 1]
        if only == 'skin': m = m & np.isin(r, ['@skin'])
        if only == 'rest': m = m & ~np.isin(r, ['@skin'])
        out[name] = (r, b.t.copy(), m)
    for o in OUTFITS: F = who(build); b = Paint(); body(F, b, o); keep('body_' + o, b)
    for s in FACES[build]: F, b = base(build, with_head=False); head(F, b, s); keep('head_' + s, b)
    F, b = base(build); ears(F, b, 'pointed'); b.touch &= ~b.face; keep('ears_pointed', b)
    for k in EARRINGS[1:]: F, b = base(build); earrings(F, b, k); keep('earrings_' + k, b)
    for k in EYES: F, b = base(build); eyes(F, b, k); keep('eyes_skin_' + k, b, 'skin'); keep('eyes_' + k, b, 'rest'); F, b = base(build); eyes(F, b, k, True); keep('shut_skin_' + k, b, 'skin'); keep('shut_' + k, b, 'rest')
    for k in BROWS: F, b = base(build); brows(F, b, k); keep('brows_' + k, b)
    for k in NOSES: F, b = base(build); nose(F, b, k); keep('nose_' + k, b)
    for k in MOUTHS: F, b = base(build); mouth(F, b, k); keep('mouth_' + k, b)
    for k in MARKS[1:]: F, b = base(build); marks(F, b, k); keep('marks_' + k, b)
    for s in FACES[build]: F, b = base(build, s); beard(F, b, 'stubble'); keep('beard_stubble_' + s, b)
    for k in BEARDS[2:]: F, b = base(build); beard(F, b, k); keep('beard_' + k, b)
    for h in HAIRS:
        for when in ('back', 'mid', 'front'):
            F, b = base(build, with_body=when != 'back', with_head=when == 'front'); hair(F, b, h, when)
            if b.touch.any(): keep('hair_%s_%s' % (when, h), b)
    for h in HATS[1:]: F, b = base(build); hat(F, b, h); keep('hat_shade_' + h, b, 'skin'); keep('hat_' + h, b, 'rest')
    for k in EYEWEAR[1:]: F, b = base(build); eyewear(F, b, k); keep('eyewear_' + k, b)
    return out


HAT_LINE = dict(FF.HAT_LINE, none=0, hood=40, headscarf=40, drover=48, wrap=54, circlet=0, mushroom=50)
CLOSED = ('hood', 'headscarf')
HIDES_EARS = ('hood', 'headscarf')


def compose(la, lk, small=False, shut=False):
    """One hero from the layers, as the game does it (src/hero_bust.gd)."""
    canvas(small); r = np.full((A.H, A.W), '', object); t = np.zeros((A.H, A.W), int); hatn = lk.get('hat', 'none'); closed = hatn in CLOSED
    def lay(name, cut=0, inside=None):
        if name not in la: return
        R, T, m = la[name]
        if cut: m = m & (A.YY >= cut)
        if inside is not None: m = m & inside
        r[m] = R[m]; t[m] = T[m]
    h = lk.get('hair', 'short'); ln = HAT_LINE[hatn]; shape = lk.get('face', 'oval'); bd = lk.get('beard', 'none'); sh = 'shut' if shut else 'eyes'
    if not closed: lay('hair_back_' + h, ln)
    lay('body_' + lk.get('outfit', 'vest'))
    if not closed: lay('hair_mid_' + h, ln)
    lay('head_' + shape)
    if lk.get('ears') == 'pointed' and not closed: lay('ears_pointed')
    lay('marks_' + lk.get('marks', 'plain')); lay('nose_' + lk.get('nose', 'button'))
    if bd not in ('short', 'full', 'long', 'moustache'): lay('mouth_' + lk.get('mouth', 'smile'))
    if not closed: lay('earrings_' + lk.get('earrings', 'none'))
    lay('beard_stubble_' + shape if bd == 'stubble' else 'beard_' + bd); lay('hat_shade_' + hatn); lay(sh + '_skin_' + lk.get('eyes', 'round')); lay('hair_front_' + h, ln, opening(hatn) if closed else None); lay('hat_' + hatn); lay('brows_' + lk.get('brows', 'natural')); lay(sh + '_' + lk.get('eyes', 'round')); lay('eyewear_' + lk.get('eyewear', 'none'))
    return r, t


LIPS = {'natural': None, 'rose': ('cloth_pink', (1, 2, 3)), 'coral': ('petal_red', (2, 3, 4)), 'red': ('petal_red', (1, 2, 3)), 'berry': ('berry', (0, 1, 3)), 'plum': ('petal_violet', (0, 1, 2))}
LIP_OF = {'skin_1': ('cloth_red', (2, 3, 4)), 'skin_2': ('cloth_red', (2, 3, 4)), 'skin_3': ('cloth_red', (1, 2, 3)), 'skin_4': ('leaf_red', (1, 2, 3)), 'skin_5': ('leaf_red', (1, 2, 3)), 'skin_6': ('leaf_red', (1, 2, 3)), 'skin_hobgoblin': ('leaf_red', (1, 2, 3)), 'skin_goblin': ('leaf_red', (2, 3, 4)), 'stone_warm': ('clay', (1, 2, 3)), 'adamant': ('magic_pink', (1, 2, 3))}
DEFAULT = dict(skin='skin_2', hair_col='hair_auburn', eye='cloth_blue', shirt='cloth_white', coat='cloth_red', scarf='cloth_teal', trim='cloth_yellow', hat_col='cloth_green', lip='natural')
DARK_HAIR = ('hair_black', 'wood_dark', 'hair_brown', 'hair_gray', 'salt', 'cloth_pink', 'cloth_blue', 'cloth_green', 'cloth_purple', 'cloth_teal')


def tones(lk):
    """The colors of every part of a look: part -> the list of its tones."""
    H = json.load(open(PATH('data/humans.json')))['tones']; g = lambda k: lk.get(k, DEFAULT[k]); hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)); T = {k: [hx(c) for c in H[g(q)]] for k, q in (('skin', 'skin'), ('hair', 'hair_col'), ('eye', 'eye'), ('shirt', 'shirt'), ('coat', 'coat'), ('scarf', 'scarf'), ('trim', 'trim'), ('hat', 'hat_col'))}
    lr, ls = LIPS[g('lip')] or LIP_OF[g('skin')]; T['lip'] = [PAL.ramp(lr)[i][:3] for i in ls]; T['lid'] = [PAL.ramp('hair_black' if g('hair_col') in DARK_HAIR else 'hair_brown')[i][:3] for i in (0, 1)]; return T


def picture(r, t, lk):
    """Colors, and the dark line round the whole of it."""
    T = tones(lk); a = np.zeros(r.shape + (4,), np.uint8); full = r != ''
    for n in set(r[full]):
        ramp = T[n[1:]] if n[0] == '@' else [c[:3] for c in PAL.ramp(n)]; m = r == n
        for k in range(8): q = m & (t == k); a[q] = (*ramp[min(k, len(ramp) - 1)][:3], 255)
    e = full & ~shrink(full); e[-1] = False; ink = PAL.col('ink', 0)
    for y, x in zip(*np.nonzero(e)): c = a[y, x, :3].astype(int); a[y, x, :3] = [int(v * .34 + w * .66) for v, w in zip(c, ink[:3])] if c.sum() > 250 else [int(v * .5 + w * .5) for v, w in zip(c, ink[:3])]
    return Image.fromarray(a, 'RGBA')


def look(what):
    """The choices side by side, to look at."""
    os.makedirs('/tmp/hero', exist_ok=True); f = ImageFont.load_default(); L_ = {b: layers(b, False) for b in BUILDS}
    LIST = {'face': list(FACES['a']), 'eyes': EYES, 'brows': BROWS, 'nose': NOSES, 'mouth': MOUTHS, 'marks': MARKS, 'ears': EARS, 'hair': HAIRS, 'beard': BEARDS, 'outfit': OUTFITS, 'hat': HATS, 'eyewear': EYEWEAR, 'earrings': EARRINGS}
    for part in what:
        full = part in ('outfit', 'hair', 'beard', 'hat', 'ears', 'earrings'); bx = (0, 0, 168, 176) if full else (44, 28, 124, 118); z = 1 if full else 3; cols = 8 if full else 5; w, h = (bx[2] - bx[0]) * z, (bx[3] - bx[1]) * z; V = LIST[part]; rows = (len(V) + cols - 1) // cols
        for bi in BUILDS:
            S = Image.new('RGB', (cols * (w + 4), rows * (h + 14)), (92, 82, 88)); d = ImageDraw.Draw(S)
            for i, v in enumerate(V):
                lk = dict(hair='bun' if bi == 'f' else 'short', nose='button' if bi == 'f' else 'straight', marks='rosy' if bi == 'f' else 'plain'); lk[part] = v; im = picture(*compose(L_[bi], lk), lk).crop(bx).resize((w, h), 0); x, y = i % cols * (w + 4), i // cols * (h + 14); S.paste(im, (x, y + 12), im); d.text((x + 3, y), v, font=f, fill=(255, 255, 255))
            S.save('/tmp/hero/%s_%s.png' % (part, bi)); print(part, bi, S.size)


def install():
    """data/hero_bust.json. blob: every layer's pixels one after another (zlib, then base64), a byte each: 0 nothing, else 1 + the place in `colors`. A layer is [x, y, wide, high, where in the blob]."""
    colors = [[p, t] for p in PARTS for t in range({'skin': 6, 'lid': 2, 'lip': 3}.get(p, 5))]; at = {('@' + p, t): i + 1 for i, (p, t) in enumerate(colors)}; blob = bytearray(); seen = {}; out = {}
    def put(R, T, m):
        ys, xs = np.nonzero(m); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; q = np.zeros((y1 - y0, x1 - x0), np.uint8)
        for y, x in zip(ys, xs):
            k = (R[y, x], int(T[y, x])); n = k[0]
            if n[0] == '@': k = (n, min(k[1], {'@skin': 5, '@lid': 1, '@lip': 2}.get(n, 4)))
            else: c = PAL.ramp(n); k = (n, min(k[1], len(c) - 1))
            if k not in at: colors.append('#%02x%02x%02x' % tuple(PAL.ramp(k[0])[k[1]][:3])); at[k] = len(colors)
            q[y - y0, x - x0] = at[k]
        raw = q.tobytes(); key = (raw, q.shape)
        if key not in seen: seen[key] = len(blob); blob.extend(raw)
        return [int(x0), int(y0), int(x1 - x0), int(y1 - y0), seen[key]]
    lines = []
    for small in (False, True):
        size = {}
        for build in BUILDS:
            la = layers(build, small); size[build] = {n: put(*v) for n, v in la.items() if v[2].any()}
        canvas(small); mk = opening('hood'); one = np.full(mk.shape, '@lid', object); size['a']['open'] = size['f']['open'] = put(one, np.zeros(mk.shape, int), mk)
        lines.append({h: int(np.nonzero(A.YY[:, 0] >= v)[0][0]) if v else 0 for h, v in HAT_LINE.items() if h in HATS}); out['small' if small else 'full'] = size
    assert len(colors) < 255
    edge = lambda c: '#%02x%02x%02x' % tuple([int(v * .34 + w * .66) for v, w in zip(c, PAL.col('ink', 0))] if sum(c) > 250 else [int(v * .5 + w * .5) for v, w in zip(c, PAL.col('ink', 0))])
    lips = {k: ['#%02x%02x%02x' % tuple(PAL.ramp(r)[i][:3]) for i in q] for k, v in list(LIPS.items()) + list(LIP_OF.items()) if v for r, q in [v]}; lids = {k: ['#%02x%02x%02x' % tuple(PAL.ramp(k)[i][:3]) for i in (0, 1)] for k in ('hair_black', 'hair_brown')}
    d = dict(sizes=[[168, 176], [71, 74]], parts=PARTS, colors=colors, line=lines, lips=lips, lids=lids, dark_hair=list(DARK_HAIR), closed=list(CLOSED), ink='#%02x%02x%02x' % tuple(PAL.col('ink', 0)[:3]), full=out['full'], small=out['small'], raw=len(blob), blob=base64.b64encode(zlib.compress(bytes(blob), 9)).decode())
    json.dump(d, open(PATH('data/hero_bust.json'), 'w'), separators=(',', ':')); print('layers:', sum(len(q) for s in ('full', 'small') for q in d[s].values()), 'colors:', len(colors), 'bytes:', len(blob), 'file:', os.path.getsize(PATH('data/hero_bust.json')))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'look': look(a[1:] or ['face', 'eyes', 'brows', 'nose', 'mouth', 'marks', 'ears', 'hair', 'beard', 'outfit', 'hat', 'eyewear', 'earrings'])
    else: install()
