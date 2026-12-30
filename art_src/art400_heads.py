"""1.28.0: heads for the people of art400_doll.py: the skull, the face set by hand, hair, beards, hats, helms and what is worn over the eyes.

A head is modeled once for each side it is seen from (and once more looking down), and set on the neck to the whole pixel. The face is a stamp: eyes, brows, nose, mouth
and marks each have a table, one for a man, one for a woman and one for a child: men keep men's eyes (a plain lid, no lashes, small) and women women's.
Hair is given in shares of the head: (ahead, up, to its right); 1 is the skin.
"""
import math
import numpy as np
from art400_doll import *

HW, HH = 38, 48
AT = (18.5, 24.0)                                                    # where the middle of a head is in its picture
MID, ROW = 18, 24                                                    # its middle column, and the row of its middle
FACES = ['oval', 'round', 'square', 'long', 'pointed', 'full']
# the jaw: how wide, how far down, how deep; the bare head has the narrowest there is, and a face is laid over it
# 1.29.0: measured so that the outline from the eyes down narrows by a pixel or two at a time, with a chin to every one of them. From the front, half the width of each row:
# oval 6 5 5 4 2, round 6 6 5 4 2, square 6 6 5 5 3, long 6 5 5 4 3 1, pointed 6 5 4 3 1, full 6 6 6 5 3 (some had a notch under the ears, or no chin at all)
JAW = {'bare': (.62, .44, .52), 'oval': (.75, .50, .60), 'round': (.87, .45, .64), 'square': (.915, .56, .58), 'long': (.75, .54, .68), 'pointed': (.75, .42, .62), 'full': (.955, .50, .64)}

# ==================================================================== the face, pixel by pixel
# k lash or pupil  e, i, j, I the eye from dark to light  w, W its white, in light and in shade  b brow  s, S skin in shadow, darker  n the nose  m, l, L the mouth: its line, the lips, in light  r blush  h hair (stubble)
KEY_ = {'k': ('ink', 0), 'K': ('ink', 1), 'e': ('eye', 0), 'i': ('eye', 1), 'j': ('eye', 2), 'I': ('eye', 3), 'w': ('salt', 4), 'W': ('salt', 2), 'b': ('hair', 0), 'B': ('hair', 1), 's': ('skin', 1), 'S': ('skin', 0), 'n': ('skin', 1), 'm': ('skin', 0),
        'l': ('lip', 2), 'L': ('lip', 3), 'd': ('lip', 1), 'r': ('skin', 5), 'H': ('skin', 4)}
# 1.29.0: one eye is drawn, the one on the left of the picture as we look at them (four wide, its outer corner at the left, the first row the lid's), and from it come both eyes
# from the front, the near one at a slant and the one that shows side on. FAR is the other eye at a slant: three wide, narrower, its outer corner at the right.
# Every one of them is open: a dark lid, some white and the color of the eye (three pixels of it or more, so that no eye is a black spot from afar). The choices differ in the lid, in how much is open and in what lies round it.
EYE = {
    'w': {'round': ['kkkk', '.wik', '.wjj', '..II'], 'wide': ['kkkk', 'kwik', '.wjj', '.wII'], 'narrow': ['....', 'kkkk', '.wij', '..jj'], 'sleepy': ['.SSS', 'kkkk', '.wjj', '..II'], 'sharp': ['kk..', '.wkk', '.wjj', '..II'], 'gentle': ['.kkk', 'kwik', '.wjj', '..II'],
          'deep': ['SSSS', '.kkk', '.wij', '..II'], 'small': ['....', '.kkk', '.wik', '..jj'], 'lashes': ['kkkk', 'kwik', 'kwjj', '..II'], 'shut': ['....', '....', 'k..k', '.kk.']},
    'm': {'round': ['....', '.kkk', '.wik', '..jj'], 'wide': ['.kkk', '.wik', '.wjj', '..jj'], 'narrow': ['....', '....', '.kkk', '.wjj'], 'sleepy': ['....', '.SSS', '.kkk', '.wjj'], 'sharp': ['....', '.k..', '.wkk', '..jj'], 'gentle': ['....', '..kk', '.kik', '.wjj'],
          'deep': ['.SSS', '.kkk', '.wjj', '.sss'], 'small': ['....', '....', '..kk', '..wj'], 'lashes': ['....', 'kkkk', '.wik', '..jj'], 'shut': ['....', '....', '....', '.kkk']},
    'k': {'round': ['kkkk', 'kwik', '.wjj', '.wII'], 'boy': ['.kkk', '.wik', '.wjj', '..II'], 'shut': ['....', '....', 'k..k', '.kk.']}}
FAR = {
    'w': {'round': ['kkk', 'ik.', 'jj.', 'II.'], 'wide': ['kkk', 'ikk', 'jj.', 'II.'], 'narrow': ['...', 'kkk', 'ij.', 'jj.'], 'sleepy': ['SS.', 'kkk', 'jj.', 'II.'], 'sharp': ['.kk', 'kk.', 'jj.', 'II.'], 'gentle': ['kk.', 'ikk', 'jj.', 'II.'],
          'deep': ['SSS', 'kk.', 'ij.', 'II.'], 'small': ['...', 'kk.', 'ik.', 'jj.'], 'lashes': ['kkk', 'ikk', 'jjk', 'II.'], 'shut': ['...', '...', 'k.k', '.k.']},
    'm': {'round': ['...', 'kk.', 'ik.', 'jj.'], 'wide': ['kk.', 'ik.', 'jj.', 'jj.'], 'narrow': ['...', '...', 'kk.', 'jj.'], 'sleepy': ['...', 'SS.', 'kk.', 'jj.'], 'sharp': ['...', '.k.', 'kk.', 'jj.'], 'gentle': ['...', 'kk.', 'ikk', 'jj.'],
          'deep': ['SS.', 'kk.', 'jj.', 'ss.'], 'small': ['...', '...', 'kk.', 'wj.'], 'lashes': ['...', 'kkk', 'ik.', 'jj.'], 'shut': ['...', '...', '...', 'kk.']},
    'k': {'round': ['kkk', 'ikk', 'jj.', 'II.'], 'boy': ['kk.', 'ik.', 'jj.', 'II.'], 'shut': ['...', '...', 'k.k', '.k.']}}
EYE_F = {k: {n: [r + '...' + r[::-1] for r in a] for n, a in T.items()} for k, T in EYE.items()}      # from the front: eleven wide, the middle on the sixth
EYE_S = EYE                                                           # side on, facing right: four wide
EYE_Q = {k: {n: [r + '..' + f for r, f in zip(a, FAR[k][n])] for n, a in T.items()} for k, T in EYE.items()}      # at a slant, coming: nine wide, from column QX on
BROW_F = {
    'w': {'natural': ['.bb.....bb.', '...........'], 'thin': ['.BB.....BB.', '...........'], 'thick': ['.bbb...bbb.', '..bb...bb..'], 'straight': ['...........', '.bbb...bbb.'], 'arched': ['..b.....b..', '.b.b...b.b.'], 'stern': ['.b.......b.', '..bb...bb..'], 'worried': ['...b...b...', '.bb.....bb.']},
    'm': {'natural': ['.bbb...bbb.', '...........'], 'thin': ['.BBB...BBB.', '...........'], 'thick': ['bbbb...bbbb', '.bbb...bbb.'], 'straight': ['...........', 'bbbb...bbbb'], 'arched': ['..bb...bb..', '.b.......b.'], 'stern': ['bb.......bb', '..bb...bb..'], 'worried': ['...b...b...', 'bbb.....bbb']}}
EYE_AT = {'w': 1, 'm': 0, 'k': 1}                                    # rows are counted from the row over the middle of the head
NOSES = ['button', 'small', 'straight', 'long', 'broad', 'hooked', 'upturned']
NOSE_F = {'button': ((0, 3, 'n'),), 'small': (), 'straight': ((0, 2, 's'), (0, 3, 'n')), 'long': ((0, 1, 's'), (0, 2, 's'), (0, 3, 'n')), 'broad': ((-1, 3, 'n'), (0, 3, 's'), (1, 3, 'n')), 'hooked': ((0, 1, 'n'), (0, 2, 's'), (0, 3, 'n'), (-1, 3, 's')), 'upturned': ((-1, 3, 'n'), (1, 3, 'n'), (0, 2, 'H'))}      # column from the middle, row from the eyes' first
NOSE_S = {'button': (1.0, -.36, .62), 'small': (.75, -.38, .55), 'straight': (1.15, -.34, .85), 'long': (1.55, -.36, .95), 'broad': (1.2, -.40, 1.05), 'hooked': (1.55, -.28, .95), 'upturned': (1.15, -.28, .62)}      # side on it is the shape of the face: how far it stands out, how high, how thick
# (1.29.0: no mouth is open at this size: full lips are the lips' own color with a lighter one under it, and on a man a soft shade; a grin is a wide smile)
MOUTH_F = {'smile': (('l', -1, 5), ('l', 0, 5), ('l', 1, 5), ('s', 0, 6)), 'calm': (('L', -1, 5), ('l', 0, 5), ('L', 1, 5)), 'smirk': (('l', -1, 5), ('l', 0, 5), ('d', 1, 4)), 'full': (('l', -1, 5), ('l', 0, 5), ('l', 1, 5), ('L', 0, 6)), 'small': (('l', 0, 5),), 'grin': (('l', -2, 4), ('l', -1, 5), ('l', 0, 5), ('l', 1, 5), ('l', 2, 4)), 'frown': (('d', -1, 5), ('d', 0, 4), ('d', 1, 5))}
MOUTH_M = {'smile': (('S', -2, 4), ('m', -1, 5), ('m', 0, 5), ('m', 1, 5), ('S', 2, 4)), 'calm': (('m', -1, 5), ('m', 0, 5), ('m', 1, 5)), 'smirk': (('m', -1, 5), ('m', 0, 5), ('m', 1, 4), ('m', 2, 4)), 'full': (('m', -1, 5), ('m', 0, 5), ('m', 1, 5), ('n', -1, 6), ('n', 0, 6), ('n', 1, 6)), 'small': (('m', 0, 5),), 'grin': (('m', -2, 4), ('m', -1, 5), ('m', 0, 5), ('m', 1, 5), ('m', 2, 4), ('S', -1, 6), ('S', 0, 6), ('S', 1, 6)), 'frown': (('m', -2, 5), ('m', -1, 4), ('m', 0, 4), ('m', 1, 4), ('m', 2, 5))}
SX = MID + 1                                                          # the column that eye begins on
QX, QM = MID - 2, MID + 3                                             # at a slant: where the near eye begins, and the middle of the face (the nose, the mouth)


def kind(o): return 'k' if BUILDS[o.get('build', 'a')].get('child') else ('w' if BUILDS[o.get('build', 'a')].get('fem') else 'm')
def boyish(o): return o.get('boy', o.get('outfit') != 'dress' and o.get('hair') not in ('twin', 'braid', 'pony', 'pigtails'))
def face_bits(o, view, expr='', nod=0, only=None):
    """Every pixel of a face: [(column, row, material, tone)]. only: just these parts of it (eyes, brows, nose, mouth, marks)."""
    out = []; kd = kind(o); y0 = ROW - 1 + nod; f = kd != 'm'; want = lambda p: only is None or p in only
    if view in 'br': return out
    def art(rows, x, y):
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch not in '. ': out.append((x + i, y + j, *KEY_[ch]))
    eyes = 'shut' if expr in ('shut', 'squint') else o.get('eyes', 'round'); br = 'stern' if expr == 'grit' else ('worried' if expr == 'squint' else o.get('brows', 'natural')); front = view in 'fq'; mid = QM if view == 'q' else MID; x0 = {'f': MID - 5, 'q': QX, 's': SX}[view]
    T = {'f': EYE_F, 'q': EYE_Q, 's': EYE_S}[view][kd]
    if kd == 'k': eyes = eyes if eyes == 'shut' else ('boy' if boyish(o) else 'round')
    if want('marks'): marks_of(o, view, y0, out)
    if want('nose') and front:
        for dx, dy, ch in NOSE_F[o.get('nose', 'button' if f else 'straight')]: out.append((mid + dx, y0 + dy, *KEY_[ch]))
    if want('mouth'):
        for ch, dx, dy in (MOUTH_F if f else MOUTH_M)[o.get('mouth', 'smile' if f else 'calm')]:
            if front: out.append((mid + dx, y0 + dy, *KEY_[ch]))
            elif dx >= 0: out.append((MID + 5 - (1 if dx else 0), y0 + dy, *KEY_[ch]))
    if want('eyes'): art(T.get(eyes, T['round']), x0, y0 + EYE_AT[kd])
    if want('brows'):
        b = BROW_F['w' if f else 'm'][br]; art(b if view == 'f' else ([r[:4] for r in b] if view == 's' else [r[:4] + '..' + (r[7:10] if f else r[7:9]) for r in b]), x0, y0 - 1)
    return out
def marks_of(o, view, y0, out):
    """Freckles, scars, age."""
    m = o.get('marks', 'plain'); at = lambda f, s, q: {'f': f, 's': s, 'q': q}[view]; put = lambda x, y, ch: out.append((MID + x, y0 + y, *KEY_[ch]))
    if o.get('freckles'): m = 'freckles'
    if o.get('old'): m = 'lines' if m == 'plain' else m
    if m == 'rosy' or (m == 'plain' and kind(o) == 'k'):
        for x in at((-5, -4, 4, 5), (1, 2), (-3, -2, 6)): put(x, 4, 'r')
    elif m == 'freckles':
        for x in at((-4, -2, 2, 4), (1, 3), (-2, 0, 5)): put(x, 4, 'n')
    elif m == 'mole': put(at(3, 2, 5), 5, 'S')
    elif m == 'scar':
        for y in (-1, 0, 1, 2, 3, 4): put(at(4 if y < 2 else 5, 1, 5 if y < 2 else 6), y, 'S' if y != 1 else 'H')
    elif m == 'nosescar':
        for x in at(range(-2, 3), range(3, 6), range(1, 6)): put(x, 3, 'S')
    elif m == 'lines':
        for x in at((-5, 5), (0,), (-3, 6)): put(x, 3, 'n'); put(x, 4, 'n')
    elif m == 'paint':
        for x in at((-5, -4, -3, 3, 4, 5), (1, 2, 3), (-3, -2, -1, 5, 6)): out.append((MID + x, y0 + 4, 'cloth_red', 2)); out.append((MID + x, y0 + 5, 'cloth_red', 1)) if (MID + x) % 2 else None
    elif m == 'bandage':
        for x in at(range(-2, 3), range(3, 6), range(1, 6)): out.append((MID + x, y0 + 3, 'fur_cream', 4 if x != at(0, 0, 3) else 2))


def eyewear_bits(o, view, nod=0):
    import art400_hats as HT; return HT.eyewear(o, view, nod)
def earring_bits(o, view, nod=0):
    e = o.get('earrings', 'none'); out = []
    if e == 'none' or view == 'b': return out
    for x, k in {'f': ((MID - 7, -1), (MID + 7, 1)), 's': ((MID - 3, 0),), 'q': ((MID - 6, 0),), 'r': ((MID + 3, 0),)}[view]:
        y = ROW + 3 + nod
        if e == 'stud': out.append((x, y, 'gold', 4))
        elif e == 'hoop': out += [(x, y, 'gold', 4), (x + (k or -1), y + 1, 'gold', 3), (x, y + 2, 'gold', 2)] + ([(x + 1, y + 1, 'gold', 2)] if not k else [])
        else: out += [(x, y, 'gold', 4), (x, y + 1, 'gold', 2), (x, y + 2, 'magic_teal', 4), (x, y + 3, 'magic_teal', 2)]
    return out


# ==================================================================== the head
class Head:
    def __init__(h, o, view, nod=0, swing=0, face='oval', bare=False):
        h.o = o; h.view = view; h.swing = swing; m = h.m = Model(); B = BUILDS[o.get('build', 'a')]; h.fem = bool(B.get('fem')); h.child = bool(B.get('child')); hs = B['hs']; h.hr = hr = HEAD * hs; h.q = hr[1] / 6.5
        h.turn = HTURN[view]; h.F = Frame((0, 0, 0), rot(-15 if nod else 0)); m.on(h.F); g = h.g = m.group(); jw, jh, jd = JAW[face if not h.child else 'round']
        m.ball(g, (0, .07 * hr[1], 0), (hr[0], hr[1] * .95, hr[2]), 'skin'); m.ball(g, (hr[0] * .20, -hr[1] * jh, 0), (hr[0] * .74, hr[1] * jd, hr[2] * jw), 'skin', k=2.2)
        for s in (1, -1): m.ball(g, (-hr[0] * .04, -hr[1] * .16, (hr[2] + .10) * s), (hr[0] * .16, hr[1] * .23, .95), 'skin', k=.25)
        if o.get('ears') == 'pointed': h.ears()
        if view == 's' and not bare and o.get('nose') != 'none': n = NOSE_S[o.get('nose', 'button' if h.fem or h.child else 'straight')]; m.ball(g, (hr[0] * .96 + n[0] * .5, hr[1] * n[1], 0), (n[0], n[2], .8), 'skin', k=.6)
    def ears(h):
        for s in (1, -1): h.m.limb(h.g, (-h.hr[0] * .05, -h.hr[1] * .12, h.hr[2] * .96 * s), (-h.hr[0] * .42, h.hr[1] * .24, (h.hr[2] + 2.6) * s), 1.15, .3, 'skin', k=.3)
    # ---------------------------------------------------------------- hair
    def cap(h, full=1.10, line=.46, back=-.60, side=0.0, thin=0.0):
        """What covers the skull. line: how high it begins over the face; back: how far down it goes behind; thin: how close it lies."""
        m, hr = h.m, h.hr; g = h.hair = m.group(); h.mat = 'hair'; f = full - thin; m.ball(g, (-hr[0] * .09, hr[1] * .14, 0), hr * V(f, f, f * .995), 'hair'); m.cutbox(g, (hr[0] * 1.0, hr[1] * (line - 1.5), 0), (hr[0] * .92, hr[1] * 1.5, hr[2] * 2), R=rot(-14)); m.cutbox(g, (0, hr[1] * (back - 1.5), 0), (hr[0] * 3, hr[1] * 1.5, hr[2] * 3)); return g
    def lock(h, pts, w0, w1=.5, k=.7, g=None): h.m.chain(h.hair if g is None else g, [V(p) * h.hr for p in pts], [(w0 + (w1 - w0) * (i / (len(pts) - 1)) ** 1.15) * h.q for i in range(len(pts))], 'hair', k=k, kin=.5)
    def tail(h, pts, ws, tie=None):
        """What hangs free: it trails behind when they move."""
        n = len(pts); sw = -.16 * h.swing; p = [V(q) + V(sw * (i / (n - 1)) ** 1.4 * 1.6, .05 * h.swing * (i / (n - 1)) if h.swing > 1 else 0, 0) for i, q in enumerate(pts)]; h.m.chain(h.hair, [V(q) * h.hr for q in p], [w * h.q for w in ws], 'hair', k=.6, kin=.6)
        if tie: h.m.ball(h.m.group(), V(tie) * h.hr, (1.0, 1.05, 1.0), h.o.get('tie', 'belt'), near=.4)
    def draw_hair(h, style, low=False):
        if style in (None, 'bald'): return
        getattr(h, 'h_' + style)()
        if low: h.m.cutbox(h.hair, V(0, 10.28, 0) * h.hr, V(4, 10, 4) * h.hr, R=rot(-7))
    def fringe(h, how, w=1.85, tip=.30):
        """Locks over the forehead: how: [(where it starts, where it ends)] from its right (1) to its left (-1)."""
        for a, b in how: y = tip + .10 * abs(b); h.lock([(.25, 1.10, a * .75), (.90, .88, (a + b) * .5), (1.10 - .22 * b * b, y, b)], w, .55)
    def back(h, y=-.55, n=4, w=2.0, r=1.08):
        """Locks down the back of the head, as far as the nape."""
        for i in range(n): z = -1 + 2 * (i + .5) / n; h.lock([(-.35, 1.05, z * .5), (-1.06 * (1 - .22 * z * z), .45, z * .85), (-r * (1 - .28 * z * z), y + .06 * (i % 2), z * .82)], w, .7)
    def h_short(h): h.cap(1.09, .50, -.45); h.fringe([(.5, .85), (.45, .35), (.35, -.2), (.1, -.72)], 1.75, .40); h.back(-.42); h.lock([(.1, 1.1, .5), (.30, .75, .98), (.16, .12, 1.06)], 1.6); h.lock([(.1, 1.1, -.5), (.30, .75, -.98), (.16, .12, -1.06)], 1.6)
    def h_crew(h):
        g = h.cap(1.05, .60, -.32); h.m.box(g, V(.22, .92, 0) * h.hr, V(.66, .26, .66) * h.hr, 'hair', k=1.2, r=1.2)
        for z in (.55, .1, -.4): h.lock([(.55, 1.1, z), (.98, 1.12, z), (1.08, .78, z)], 1.3, .7)
    def h_buzz(h): h.cap(1.035, .58, -.30)
    def h_sidepart(h): h.cap(1.09, .52, -.42); h.fringe([(.62, .30), (.60, -.25), (.52, -.78)], 2.1, .44); h.lock([(.2, 1.14, .62), (.55, .82, .92), (.30, .25, 1.04)], 1.5); h.lock([(.3, 1.2, .55), (.2, 1.22, -.3), (.2, .55, -1.06)], 2.0, .8); h.back(-.40)
    def h_tousled(h):
        h.cap(1.10, .50, -.50)
        for p, a, b in (([(.30, 1.10, .35), (.86, .92, .10), (1.08, .40, -.42)], 2.1, .7), ([(.35, 1.10, .45), (.92, .86, .52), (1.04, .38, .34)], 2.0, .6), ([(.2, 1.08, .3), (.72, .86, -.42), (.88, .24, -.88)], 2.0, .6), ([(.2, 1.05, .6), (.66, .72, .84), (.66, .08, 1.02)], 1.8, .6), ([(-.2, 1.1, -.4), (-.1, .7, -1.02), (.10, -.1, -1.08)], 1.8, .7),
                        ([(-.5, .9, .4), (-1.08, .5, .5), (-1.16, -.35, .55)], 2.0, .6), ([(-.5, .9, -.4), (-1.08, .5, -.5), (-1.16, -.4, -.45)], 2.0, .6), ([(-.1, 1.12, .2), (-.45, 1.30, .05), (-.95, 1.30, -.15)], 1.7, .5), ([(.2, 1.15, .1), (-.1, 1.34, -.35), (-.3, 1.34, -.85)], 1.5, .4), ([(-.6, .9, 0), (-1.1, .95, .2), (-1.42, .72, .3)], 1.7, .4)): h.lock(p, a, b)
    def h_messy(h):
        h.cap(1.10, .50, -.52)
        for p in (([(.3, 1.1, .5), (.95, .85, .7), (1.0, .30, .62)]), ([(.3, 1.1, .1), (1.0, .9, .1), (1.14, .42, -.02)]), ([(.3, 1.1, -.3), (.9, .85, -.5), (.96, .28, -.70)]), ([(0, 1.1, .6), (.3, 1.0, 1.05), (.35, .55, 1.38)]), ([(0, 1.1, -.6), (.3, .9, -1.05), (.2, .35, -1.36)]), ([(0, 1.1, 0), (.1, 1.35, .35), (.3, 1.52, .55)]), ([(-.2, 1.1, -.2), (-.3, 1.38, -.45), (-.2, 1.50, -.85)]),
                  ([(-.5, 1, .3), (-1.1, 1.0, .5), (-1.42, .85, .6)]), ([(-.6, .8, -.3), (-1.15, .5, -.5), (-1.5, .30, -.6)]), ([(-.6, .6, .2), (-1.1, .1, .3), (-1.38, -.30, .45)]), ([(-.5, .4, -.5), (-1.0, -.1, -.6), (-1.12, -.52, -.72)]), ([(-.3, .5, .9), (-.4, 0, 1.1), (-.30, -.42, 1.12)]), ([(-.3, .5, -.9), (-.4, 0, -1.1), (-.35, -.42, -1.1)])): h.lock(p, 1.8, .4)
    def h_spiky(h):
        h.cap(1.08, .52, -.40)
        for x, z, l in ((.75, .1, 1.45), (.55, .55, 1.40), (.55, -.45, 1.42), (.15, .15, 1.62), (.05, .72, 1.40), (.05, -.70, 1.40), (-.35, .35, 1.55), (-.35, -.35, 1.55), (-.75, 0, 1.42), (-.8, .5, 1.28), (-.8, -.5, 1.28)): d = unit((x * 1.0, 1.05 - .35 * abs(x), z)); h.lock([d * .85, d * 1.15, d * l + V(-.05, .05, 0)], 2.0, .25)
        h.fringe([(.6, .70), (-.5, -.62)], 1.5, .48); h.back(-.42, 4, 1.7)
    def h_slick(h):
        h.cap(1.09, .62, -.50)
        for z in (-.72, -.36, 0, .36, .72): h.lock([(.72, .92, z), (.0, 1.20 - .22 * abs(z), z * 1.05), (-.95, .72, z * .9), (-1.12, -.30, z * .7)], 1.6, .9)
    def h_undercut(h):
        g = h.cap(1.03, .60, -.38); t = h.m.group(); h.hair = t; h.m.ball(t, V(-.02, .52, -.06) * h.hr, V(1.02, .70, .92) * h.hr, 'hair'); h.m.cutbox(t, V(0, -.86, 0) * h.hr, V(3, 1.2, 3) * h.hr); h.m.cutbox(t, V(1.02, -.42, 0) * h.hr, V(.95, 1.0, 2) * h.hr, R=rot(-14))
        for p in ([(.3, 1.18, .5), (.92, .98, 0), (1.06, .42, -.55)], [(.2, 1.2, .5), (.62, 1.05, -.5), (.72, .30, -.98)], [(.0, 1.2, .45), (.1, 1.12, -.6), (.05, .22, -1.12)], [(.3, 1.15, .55), (.95, .95, .45), (1.08, .55, .05)], [(-.2, 1.15, .3), (-.75, 1.0, -.4), (-.95, .25, -.75)]): h.lock(p, 2.0, .6)
        h.m.shade(g, V(-.05, .1, 1.05) * h.hr, V(1.2, 1.2, .5) * h.hr, -1, only='hair')
    def h_quiff(h):
        h.cap(1.06, .58, -.38)
        for z, l in ((.5, 1.45), (.15, 1.58), (-.25, 1.55), (-.6, 1.40)): h.lock([(.35, 1.0, z), (1.0, 1.05, z), (1.02, l - .05, z * .9), (.55, l + .05, z * .8)], 1.9, 1.0)
        for z in (-.5, 0, .5): h.lock([(.2, 1.2, z), (-.6, 1.15, z), (-1.08, .55, z * .8)], 1.7, .9)
        h.back(-.36, 4, 1.6)
    def h_swept(h):
        h.cap(1.10, .54, -.55); h.fringe([(.62, .55), (.62, -.05), (.55, -.62)], 2.2, .42)
        for p in ([(.2, 1.15, .6), (-.1, 1.0, -.7), (-.35, .1, -1.16)], [(.1, 1.2, .5), (-.5, 1.15, -.3), (-1.15, .35, -.65)], [(-.1, 1.15, .6), (-.8, .95, .3), (-1.25, .1, .15)], [(-.1, 1.0, .8), (-.6, .5, 1.02), (-1.1, -.35, .72)], [(-.6, .6, -.5), (-1.1, 0, -.6), (-1.2, -.60, -.5)]): h.lock(p, 2.0, .5)
    def h_flattop(h): g = h.cap(1.05, .58, -.36); h.m.box(g, V(-.06, 1.02, 0) * h.hr, V(.92, .36, .94) * h.hr, 'hair', k=.6, r=.8, R=rot(3))
    def h_crest(h):
        g = h.cap(1.02, .60, -.34); h.m.shade(g, V(0, .3, 0) * h.hr, V(1.4, 1.4, 1.4) * h.hr, -1, only='hair'); t = h.m.group(); h.hair = t; n = 7
        for i in range(n): a = math.radians(38 + 124 * i / (n - 1)); d = V(math.cos(a), math.sin(a) + .06, 0); h.lock([d * .95, d * 1.22, d * (1.58 - .10 * abs(i - 2.5)) + V(-.12, .02, 0)], 1.75, .45)
    def h_topknot(h):
        h.h_slick(); m, hr = h.m, h.hr; g = m.group(); m.ball(g, V(-.42, 1.32, 0) * hr, V(2.4, 2.1, 2.4) * h.q, 'hair'); m.ball(m.group(), V(-.36, 1.06, 0) * hr, (1.7, .55, 1.7), h.o.get('tie', 'belt'), near=.3); h.lock([(-.5, 1.4, 0), (-.8, 1.62, .2), (-1.05, 1.55, .3)], 1.0, .3, g=g)
    def h_receding(h):
        g = h.cap(1.05, .98, -.48); h.m.cutbox(g, V(.62, 1.42, 0) * h.hr, V(1.0, .92, 2) * h.hr, R=rot(-20))
        for s in (1, -1): h.lock([(.06, .56, .98 * s), (.14, .16, 1.08 * s), (.10, -.18, 1.08 * s)], 1.8, 1.0); h.lock([(-.1, .72, .78 * s), (-.6, .55, .86 * s), (-.95, .1, .7 * s)], 1.9, 1.1)
        h.back(-.44, 4, 1.7)
    def h_curtains(h):
        h.cap(1.10, .58, -.52)
        for s in (1, -1): h.lock([(.35, 1.18, .05 * s), (.98, .92, .32 * s), (.98, .42, .74 * s), (.78, .02, .92 * s)], 1.9, .6); h.lock([(.1, 1.16, .2 * s), (.5, .85, .85 * s), (.35, .05, 1.10 * s)], 1.9, .7)
        h.back(-.50)
    def h_mullet(h):
        h.h_short()
        for z in (-.7, -.25, .25, .7): h.lock([(-.7, .3, z), (-1.05, -.45, z * .95), (-1.0, -1.12 - .08 * (z > 0), z * .95), (-1.22, -1.42, z)], 2.0, .5)
    def h_shaggy(h):
        h.cap(1.12, .46, -.70); h.fringe([(.6, .86), (.45, .42), (.1, -.05), (-.3, -.50), (-.6, -.90)], 1.9, .30)
        for s in (1, -1): h.lock([(0, 1.0, .7 * s), (.18, .4, 1.12 * s), (.22, -.55, 1.12 * s)], 2.0, .5); h.lock([(-.4, .9, .7 * s), (-.55, .1, 1.12 * s), (-.42, -.92, 1.08 * s)], 2.1, .5)
        h.back(-.92, 4, 2.2, 1.12); h.lock([(-.2, 1.15, .2), (-.6, 1.28, .3), (-1.0, 1.22, .45)], 1.5, .4)
    def h_lowpony(h): h.h_slick(); h.tail([(-1.02, -.18, 0), (-1.32, -.55, .05), (-1.30, -1.25, .08), (-1.18, -1.72, .05)], [1.7, 1.9, 1.5, .5], (-1.12, -.26, 0))
    def h_pony(h):
        h.cap(1.09, .46, -.42); h.fringe([(.55, .82), (.50, .30), (.40, -.25), (.15, -.80)], 1.85, .34)
        for s in (1, -1): h.lock([(.1, 1.08, .55 * s), (.42, .62, .98 * s), (.42, -.28, 1.02 * s)], 1.5, .5); h.lock([(.1, 1.0, .75 * s), (-.55, .85, .7 * s), (-1.0, .62, .15 * s)], 1.7, 1.3)
        h.tail([(-1.02, .62, 0), (-1.50, .62, 0), (-1.72, -.10, 0), (-1.55, -.95, 0), (-1.72, -1.35, 0)], [1.8, 2.2, 2.2, 1.7, .5], (-1.12, .66, 0))
    def sheet_(h, y, w=2.3, wave=0.0, n=5, r=1.10):
        """Long hair hanging loose behind, to a height y."""
        for i in range(n):
            z = -1 + 2 * i / (n - 1); p = [(-.4, 1.0, z * .5), (-1.05 * (1 - .32 * z * z), .15, z * 1.0)]; k = 5; sw = -.05 * h.swing
            for j in range(1, k): t = j / (k - 1); p.append((-r * (1 - .30 * z * z) + sw * t * t * 3 + wave * .5 * math.sin(j * 2.4 + i), .15 + (y - .15 - .10 * (i % 2)) * t, z * (1.02 + .04 * t) + wave * math.sin(j * 2.4 + i * 1.3)))
            h.lock(p, w, .8, .9)
    def h_long(h):
        h.cap(1.11, .50, -.72); h.sheet_(-1.95)
        for p, a, b in (([(.25, 1.14, .25), (.92, .86, -.20), (.90, .22, -.86), (.62, -.35, -1.04)], 2.0, .6), ([(.25, 1.14, .30), (.88, .82, .58), (.78, .20, .92), (.52, -.35, 1.05)], 1.9, .6)): h.lock(p, a, b)
        for s in (1, -1): h.lock([(-.2, 1.0, .7 * s), (-.12, .2, 1.10 * s), (.02, -.7, 1.10 * s), (.10, -1.62, .98 * s)], 1.9, .5)
    def h_wavy(h):
        h.cap(1.12, .50, -.72); h.sheet_(-1.75, 2.5, .10); h.fringe([(.35, .78), (.28, -.35), (.18, -.88)], 2.0, .36)
        for s in (1, -1): h.lock([(-.1, 1.0, .72 * s), (.10, .3, 1.16 * s), (-.06, -.25, 1.06 * s), (.14, -.85, 1.24 * s), (.02, -1.50, 1.08 * s)], 2.1, .7)
    def h_bob(h):
        h.cap(1.12, .44, -.75); h.fringe([(.55, .82), (.32, .40), (0, 0), (-.32, -.42), (-.55, -.84)], 1.9, .30)
        for s in (1, -1): h.lock([(.1, 1.05, .6 * s), (.42, .4, 1.06 * s), (.46, -.55, 1.06 * s), (.56, -.88, .90 * s)], 2.0, .8); h.lock([(-.3, .95, .75 * s), (-.3, .1, 1.18 * s), (-.12, -.92, 1.10 * s)], 2.2, 1.0)
        h.back(-.92, 4, 2.3, 1.14)
    def h_bun(h):
        h.cap(1.08, .50, -.48); h.fringe([(.4, .80), (.3, -.30), (.2, -.85)], 1.8, .42)
        for s in (1, -1): h.lock([(.1, 1.05, .6 * s), (.40, .5, 1.0 * s), (.40, -.30, 1.02 * s)], 1.3, .4); h.lock([(.1, 1.0, .7 * s), (-.6, .95, .55 * s), (-.85, .95, .1 * s)], 1.7, 1.4)
        m, hr = h.m, h.hr; g = m.group(); m.ball(g, V(-.62, 1.26, 0) * hr, V(2.7, 2.4, 2.7) * h.q, 'hair'); h.lock([(-.95, 1.2, .3), (-.62, 1.62, 0), (-.25, 1.2, -.3)], .9, .8, .4, g=g); m.ball(m.group(), V(-.52, 1.0, 0) * hr, (1.9, .5, 1.9), h.o.get('tie', 'belt'), near=.25)
    def h_buns(h):
        h.cap(1.08, .46, -.48); h.fringe([(.5, .80), (.2, .26), (-.2, -.28), (-.5, -.82)], 1.8, .34); m, hr = h.m, h.hr
        for s in (1, -1): h.lock([(.1, 1.05, .6 * s), (.42, .5, 1.0 * s), (.42, -.30, 1.02 * s)], 1.3, .4); g = m.group(); m.ball(g, V(-.10, 1.22, .88 * s) * hr, V(2.45, 2.35, 2.45) * h.q, 'hair'); m.ball(m.group(), V(-.08, .94, .74 * s) * hr, (1.7, .5, 1.7), h.o.get('tie', 'belt'), near=.25)
        h.back(-.46)
    def h_braid(h):
        h.cap(1.09, .56, -.50); m, hr, q = h.m, h.hr, h.q; sw = h.swing
        for s in (1, -1): h.lock([(.25, 1.12, .05 * s), (.88, .84, .42 * s), (.80, .10, .96 * s)], 1.9, .8); h.lock([(-.1, 1.10, .15 * s), (.35, .75, .92 * s), (.05, -.30, 1.08 * s)], 2.0, 1.0)
        h.back(-.48); s = -1; pts = [(-.55, -.42, -.75), (-.25, -.86, -1.05), (.40, -1.26, -.98), (.64, -1.76, -.84), (.62 - .10 * sw, -2.22, -.80)]; w = [1.8, 1.8, 1.65, 1.45, 1.15]; g = m.group()
        for i in range(len(pts) - 1):
            a, b = V(pts[i]) * hr, V(pts[i + 1]) * hr
            for t in (.0, .5): m.ball(g, lerp(a, b, t), (w[i] * q, w[i] * .92 * q, w[i] * 1.05 * q), 'hair', k=.30)
        e = V(pts[-1]) * hr; m.ball(m.group(), e, (.95, .7, .95), h.o.get('tie', 'belt'), near=.5); m.limb(g, e + V(0, -.7, 0), e + V(.1, -2.2, .1), 1.05 * q, .4, 'hair', k=.2)
    def h_pigtails(h):
        h.cap(1.10, .42, -.50); h.fringe([(.5, .74), (.18, .24), (-.18, -.26), (-.5, -.76)], 1.9, .32); m, hr = h.m, h.hr; sw = -.10 * h.swing
        for s in (1, -1): m.ball(m.group(), V(-.12, .50, 1.10 * s) * hr, (1.1, 1.2, .8), h.o.get('tie', 'belt'), near=.5); h.lock([(-.16, .56, 1.24 * s), (-.20 + sw, .25, 1.62 * s), (-.05 + sw * 2, -.42, 1.58 * s), (.0 + sw * 3, -.82, 1.36 * s)], 1.75, .6); h.lock([(-.16, .5, 1.24 * s), (-.52 + sw, .05, 1.52 * s), (-.48 + sw * 2, -.52, 1.46 * s)], 1.6, .5)
        h.back(-.46)
    def h_twin(h):
        h.cap(1.10, .44, -.52); h.fringe([(.5, .80), (.2, .28), (-.2, -.30), (-.5, -.82)], 1.9, .32); m, hr = h.m, h.hr; sw = -.09 * h.swing
        for s in (1, -1): h.lock([(.1, 1.05, .6 * s), (.45, .5, 1.0 * s), (.45, -.32, 1.0 * s)], 1.3, .4); m.ball(m.group(), V(-.42, .52, 1.02 * s) * hr, (1.1, 1.1, .85), h.o.get('tie', 'belt'), near=.5); h.lock([(-.5, .56, 1.10 * s), (-.72 + sw, .30, 1.52 * s), (-.62 + sw * 2, -.60, 1.62 * s), (-.50 + sw * 3, -1.55, 1.42 * s), (-.44 + sw * 4, -2.05, 1.22 * s)], 1.9, .5)
        h.back(-.48)
    def tufts(h, full, w, y0, seed=4, front=.55):
        rng = np.random.RandomState(seed); q = h.q
        for y, n, r0 in ((1.02, 5, .52), (.74, 9, .90), (.40, 10, 1.08), (.04, 8, 1.12), (-.30, 7, 1.08), (-.62, 6, .98), (-.92, 5, .86)):
            if y < y0: continue
            for i in range(n):
                a = TAU * (i + .5 * (n % 2) + rng.rand() * .2) / n if y > .5 else math.radians(68) + math.radians(224) * i / (n - 1); x, z = math.cos(a) * r0 * full, math.sin(a) * r0 * full
                if x > .55 and y < front: continue
                h.m.ball(h.hair, V(x * .98 - .04, y * full + .10, z) * h.hr, w * q, 'hair', k=.45)
    def h_curly(h): h.cap(1.08, .50, -.45); h.tufts(1.04, 1.75, -.35 if not h.fem else -.95)
    def h_afro(h): h.cap(1.22, .56, -.42); h.tufts(1.20, 2.1, -.35, 7, .62)
    def h_locs(h):
        h.cap(1.08, .54, -.50); n = 13
        for i in range(n): a = math.radians(48 + 264 * i / (n - 1)); c, s = math.cos(a), math.sin(a); l = -1.05 - .14 * (i % 2); h.lock([(c * .3, 1.12, s * .3), (c * .98, .62, s * .98), (c * 1.12 - .02 * h.swing, -.3, s * 1.12), (c * 1.10 - .06 * h.swing, l, s * 1.10)], 1.15, .95, .35)
        h.lock([(.4, 1.15, .1), (.98, .85, .55), (.95, .30, .85)], 1.15, .8, .3); h.lock([(.4, 1.15, -.1), (.98, .85, -.55), (.95, .30, -.85)], 1.15, .8, .3); h.lock([(.4, 1.15, 0), (1.05, .88, .05), (1.10, .48, .22)], 1.1, .8, .3)

    # ---------------------------------------------------------------- beards
    def beard(h, style):
        m, hr, q = h.m, h.hr, h.q; g = m.group(); mat = 'beard' if h.o.get('cols', {}).get('beard') else 'hair'
        if style == 'stubble': m.paint(h.g, V(.42, -.80, 0) * hr, V(.78, .46, .95) * hr, 'stubble', only='skin'); m.paint(h.g, V(1.0, -.52, 0) * hr, V(.32, .10, .42) * hr, 'stubble', only='skin'); return
        mou = lambda w=1.0, y=-.46: [m.limb(g, V(1.0, y, .04 * s) * hr, V(.84, y - .16, .50 * s * w) * hr, .95 * q, .5, mat, k=.4) for s in (1, -1)]
        side = lambda lo=-.55, w=1.4: [m.chain(g, [V(.10, .02, .98 * s) * hr, V(.26, -.40, .92 * s) * hr, V(.46, lo - .12, .66 * s) * hr], [.8 * q, w * q, w * q], mat, k=.8) for s in (1, -1)]
        if style == 'moustache': mou(1.15); return
        if style == 'chops': side(-.5, 1.5); return
        if style == 'walrus': side(-.42, 1.5); mou(1.2); m.limb(g, V(1.02, -.50, 0) * hr, V(.92, -.66, 0) * hr, 1.0 * q, .7, mat, k=.4); return
        if style == 'goatee': mou(.8); m.chain(g, [V(.86, -.86, 0) * hr, V(.84, -1.18, 0) * hr], [1.6 * q, .7], mat, k=.6); return
        if style == 'short': m.ball(g, V(.22, -.50, 0) * hr, V(.80, .62, .86) * hr, mat); m.cutbox(g, V(.5, .42, 0) * hr, V(2, .78, 2) * hr); m.cut(g, V(1.05, -.40, 0) * hr, V(.42, .15, .44) * hr); m.cutbox(g, V(-1.0, 0, 0) * hr, V(.95, 2, 2) * hr); side(-.5, 1.0); return
        m.ball(g, V(.40, -.72, 0) * hr, V(.62, .55, .78) * hr, mat); side(-.62, 1.6); mou(1.0)
        if style == 'long':                                          # 1.29.0: as wide as the jaw where it leaves it, and in locks that come together to a point on the chest (it was one narrow strip)
            m.ball(g, V(.46, -.96, 0) * hr, V(.50, .50, .74) * hr, mat, k=1.2)
            for z, y, w in ((0, -2.14, 2.1), (.30, -1.86, 1.8), (-.30, -1.86, 1.8), (.52, -1.44, 1.35), (-.52, -1.44, 1.35)): m.chain(g, [V(.52, -.90, z * 1.10) * hr, V(.62, -1.36, z * .92) * hr, V(.66, y, z * .52) * hr], [w * q, w * .92 * q, .5], mat, k=.55, kin=.8)
        else: m.chain(g, [V(.5, -.8, 0) * hr, V(.60, -1.32, 0) * hr], [2.7 * q, 1.0], mat, k=1.5)
        m.cut(g, V(1.04, -.60, 0) * hr, V(.26, .07, .30) * hr)

    def shot(h, lie=0): return h.m.look(HW, HH, turn=h.turn, tilt=0 if lie else TILT, cx=AT[0], foot=AT[1], ss=4, light=LAID if lie else LIGHT)


CACHE = {}
WINDOW_F = [(x, y) for y in range(ROW, ROW + 4) for x in list(range(MID - 5, MID - 1)) + list(range(MID + 2, MID + 6))]
WINDOW_S = [(x, y) for y in range(ROW, ROW + 4) for x in range(SX, SX + 4)]
WINDOW_Q = [(x, y) for y in range(ROW, ROW + 4) for x in list(range(QX, QX + 4)) + list(range(QX + 6, QX + 9))]
WINDOWS = {'f': WINDOW_F, 's': WINDOW_S, 'q': WINDOW_Q}
def head(o, view, q, parts=None, face=None):
    """The whole head as a Pic, its middle at AT. parts: None for all of it."""
    want = lambda p: parts is None or p in parts; nod = q['nod']; sw = q['swing'] if want('hair') and o.get('hair') in SWINGS else 0
    k = repr((view, q['lie'], nod, sw, q['expr'] if want('face') else '', sorted((a, str(b)) for a, b in o.items() if a not in ('cols',)), sorted(parts) if parts else None, face, bool(o.get('cols', {}).get('beard'))))
    if k in CACHE: return CACHE[k]
    h = Head(o if want('ears') else dict(o, ears='round'), view, nod, sw, face or o.get('face', 'oval'), bare=not want('face') and not want('nose')); low = bool(o.get('hat') and (want('hat') or o['hat'] == 'low') and o['hat'] not in OPEN_HATS) or bool(o.get('helm') and want('helm')); style = o.get('hair', 'short')
    if o.get('hat') in HOODS and want('hat') and style in TUCKED: style = 'short'
    if want('hair'): h.draw_hair(style, low)
    if want('hair') and want('hat') and o.get('hat') in HOODS and style not in (None, 'bald'): h.m.cutbox(h.hair, V(-1.55, 0, 0) * h.hr, V(1.25, 3, 3) * h.hr)      # 1.29.0: (what is under the back of a hood stays under it)
    if want('beard') and o.get('beard', 'none') != 'none': h.beard(o['beard'])
    if want('hat') and o.get('hat'): import art400_hats as HT; HT.hat(h, o['hat'], o)
    if want('helm') and o.get('helm'): import art400_hats as HT; HT.helm(h, int(o['helm']))
    if want('hat') and o.get('goggles'): import art400_hats as HT; HT.goggles(h, o['goggles'])
    if want('hat') and (o.get('named') or {}).get('feather'): import art400_hats as HT; HT.feather(h, o['named']['feather'])
    p = Pic.of(h.shot(q['lie']), {'stubble': dict(cuts=(.14, .34, .80), shift=-1, lo=0), **getattr(h, 'how', {})}, grp=100); p.m[p.m == 'stubble'] = 'skin'
    for w in getattr(h, 'after', []):                                # the eyes of a closed helm
        if w[0] == 'dark':
            for y in range(w[1], w[2] + 1):
                for x in range(HW):
                    if p.m[y, x] in ('skin', 'hair'): p.put(x, y, 'ink', 0 if y > w[1] + 1 else 1)
        else: p.put(*w)
    if want('face'):
        win = WINDOWS.get(view, []) if not (o.get('helm') and want('helm')) else []
        for x, y in win:
            y += nod
            if p.m[y, x] in ('hair',): p.m[y, x] = 'skin'; p.t[y, x] = 2
        for x, y, mat, t in face_bits(o, view, q['expr'], nod):
            if p.m[y, x] in ('skin', 'stubble') or ((x, y - nod) in win and p.m[y, x] != ''): p.put(x, y, mat, t)      # (never past the edge of the face)
    if want('ears'):
        for x, y, mat, t in earring_bits(o, view, nod): p.put(x, y, mat, t, True)
    if want('eyewear'):
        for x, y, mat, t in eyewear_bits(o, view, nod): p.put(x, y, mat, t)
    if want('hat') and o.get('named'): import art400_hats as HT; HT.named(p, h, o, view)
    CACHE[k] = p; return p
SWINGS = ('pony', 'lowpony', 'long', 'wavy', 'braid', 'pigtails', 'twin', 'locs')
OPEN_HATS = ('beret', 'circlet')
TUCKED = ('crest', 'pony', 'lowpony', 'twin', 'pigtails', 'braid', 'bun', 'buns', 'topknot', 'afro', 'spiky', 'long', 'wavy', 'bob', 'locs', 'mullet', 'shaggy', 'curly')      # under a hood or a headscarf
HOODS = ('hood', 'headscarf', 'habit')
