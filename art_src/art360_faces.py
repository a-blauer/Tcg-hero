"""1.25.0: everybody seen up close, painted as the eleven at the Gilded Hand are (art350_rivals.py): the shopkeepers, whoever stands at your counter,
your staff, the regulars at the tavern, the masters of the Ring, Wren. The parts are in art360_parts.py; who has what is here.

  python3 art360_faces.py look <names|crowd|keepers|tavern|masters|kids|fine>   draws them to /tmp/face/look.png, twice their size (--one: their own size)
  python3 art360_faces.py small <names...>                                      the same people at 64 x 64, three times their size
  python3 art360_faces.py [names]                                               installs assets/busts/<name>.png (168 x 352: the second half has their eyes
                                                                                shut, for a blink) and assets/portraits/<name>.png (64 x 64) and <name>_s.png (32 x 32)

Clothes, hair and hat come from the recipe of the small figure (art92_people.py), so that nobody changes when you come closer; the face is a throw of
their own dice (FACE sets by hand what matters for somebody in particular), and whoever has a name has something that nobody else has (`over`, `extra`).
"""
import sys, os, json, zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import art350_rivals as A
import art360_parts as Q
from art350_rivals import CX, FH, spl, poly, oval, box, stroke, grow, shrink, lock, braid, fur
from art92_common import P as PATH

A.INKS.update({'shade': ('silver', 2), 'glint': ('petal_white', 4), 'mouth': 'petal_red', 'teeth': ('petal_white', 3)})      # none of these is a color of cloth, which may change
IRIS = {'cloth_blue': 'petal_blue', 'cloth_green': 'leaf_dark', 'cloth_brown': 'dirt', 'hair_black': 'soil', 'slate': 'slate', 'cloth_purple': 'petal_violet', 'gold': 'gold', 'cloth_teal': 'leaf_teal', 'cloth_red': 'petal_red'}
CLOSED = ('hood', 'headscarf', 'habit')                              # what covers all the hair


class Who(dict):
    __getattr__ = dict.get
    __setattr__ = dict.__setitem__


# ==================================================================== the face
class straight:
    """Eyes are drawn upright wherever they come to stand on a head held to one side: turned pixels would blur them."""
    def __enter__(s): s.p = A.PLACED; s.x, s.y = A.XX, A.YY; A.place()
    def __exit__(s, *_): A.PLACED = s.p; A.XX, A.YY = s.x, s.y


def nose(F, b):
    kind, size = F.nose; x, y = CX + F.turn * 1.7, F.nose_y; sk = F.sk
    if kind == 'button': A.nose(b, x, y, size); return
    if kind == 'long': b.line([(x - 2.6, y - 13), (x - 2.0, y - 6), (x - 3.4, y - 1)], -1, 1.2, 1.0, clip=b.face); A.nose(b, x, y + 1.4, size * 1.05)
    elif kind == 'broad': A.nose(b, x, y, size * 1.1); [b.tone(oval(x + sx * 5.0 * size, y + .6, 2.4 * size, 2.0 * size) & b.face & ~oval(x + sx * 4.2 * size, y - .4, 2.0 * size, 1.7 * size), -1) for sx in (-1, 1)]
    elif kind == 'hook': b.line([(x + 1.5, y - 14), (x + 3.8, y - 7), (x + 2.8, y - 2)], -1, 1.5, 1.2, clip=b.face); b.tone(oval(x - .4, y - 7.5, 1.4, 3.2) & b.face, 1); A.nose(b, x, y + 2, size * 1.1); b.line([(x - 3, y + 4.2), (x + .5, y + 5.6), (x + 3.2, y + 4)], -1, 1.2, 1.0, clip=b.face)
    elif kind == 'up': A.nose(b, x, y - 1, size * .92); b.dots([(x - 1.6, y + 1.6), (x + 1.8, y + 1.6)], sk, 0)


def mouth(F, b):
    kind, w = F.mouth; x, y = CX + F.turn * 1.2, F.mouth_y; lip = F.lips; k = A.INKS
    if kind in ('smirk', 'flat'): A.mouth(b, y, kind, w, x, lip)
    elif kind == 'smile':                                              # shut, the corners a little up
        b.flat(stroke([(x - w * .74, y - .6), (x - w * .36, y + 1.2), (x + w * .36, y + 1.2), (x + w * .74, y - .6)], 1.5) & b.face, F.sk, 0); b.tone(stroke([(x - 2.8, y + 5.0), (x + 2.8, y + 5.0)], 1.3) & b.face, -1); [b.tone(oval(x + sx * (w * .74 + 1.2), y - 1.2, 1.1, 1.1) & b.face, -1) for sx in (-1, 1)]
        if lip: b.flat(stroke([(x - w * .52, y + 2.2), (x, y + 3.0), (x + w * .52, y + 2.2)], 1.7, .9) & b.face, lip[0], lip[1])
    elif kind == 'teeth':                                              # a small open smile: a line of teeth, no more
        m = poly([(x - w * .72, y - .8), (x, y + .2), (x + w * .72, y - .8), (x + w * .50, y + 2.9), (x, y + 3.7), (x - w * .50, y + 2.9)]); b.flat(grow(m) & b.face, F.sk, 0); b.flat(m, *k['teeth']); b.flat(m & (A.YY > y + 2.7), k['mouth'], 0); b.tone(stroke([(x - 2.8, y + 6.8), (x + 2.8, y + 6.8)], 1.3) & b.face, -1); [b.tone(oval(x + sx * (w * .72 + 1.8), y - 1.4, 1.1, 1.2) & b.face, -1) for sx in (-1, 1)]
    elif kind in ('grin', 'laugh', 'gap'):                             # wide open. Nobody wears this now: the player found such faces far too intense (1.25.0)
        h = 1.0 if kind != 'laugh' else 1.35; y -= 1.4 if kind != 'laugh' else 3.0
        m = poly([(x - w, y - 1.8), (x - w * .4, y - .2), (x, y + .2), (x + w * .4, y - .2), (x + w, y - 1.8), (x + w * .74, y + 4.6 * h), (x + w * .3, y + 7.6 * h), (x, y + 8.2 * h), (x - w * .3, y + 7.6 * h), (x - w * .74, y + 4.6 * h)]); e = grow(m) & ~m & b.face; b.flat(e, F.sk, 0)
        b.flat(m, k['mouth'], 0); t = m & (np.abs(A.XX - x) < w * .78) & (A.YY > y - .6) & (A.YY < y + 2.6 - .10 * np.abs(A.XX - x)); b.flat(t, *k['teeth']); b.flat(m & oval(x, y + 8.4 * h, w * .52, 3.4 * h), k['mouth'], 2)
        if kind == 'gap': b.flat(box(x + 1, y - 1, x + 3, y + 3) & m, k['mouth'], 0)
        for sx in (-1, 1): b.tone(oval(x + sx * (w + 2.0), y - 2.2, 1.4, 1.6) & b.face, -1)
    elif kind == 'open':                                               # a small o: saying something
        m = oval(x, y + 1.6, w * .42, 3.4); b.flat(grow(m) & b.face, F.sk, 0); b.flat(m, k['mouth'], 0); b.flat(m & (A.YY > y + 2.6), k['mouth'], 2); b.tone(stroke([(x - 3, y + 7.4), (x + 3, y + 7.4)], 1.2) & b.face, -1)
    elif kind == 'lips':                                               # full lips, shut
        r, t = lip or (F.sk, 1); u = poly([(x - w * .72, y + .8), (x - w * .30, y - 1.9), (x, y - .9), (x + w * .30, y - 1.9), (x + w * .72, y + .4), (x, y + 1.6)]); l = poly([(x - w * .60, y + 1.2), (x, y + 1.6), (x + w * .60, y + 1.0), (x + w * .26, y + 4.6), (x, y + 5.2), (x - w * .28, y + 4.6)])
        b.flat(u & b.face, r, max(0, t - 1)); b.flat(l & b.face, r, t); b.flat(oval(x - 1.4, y + 2.9, 1.8, .9) & l, r, min(4, t + 1)); b.flat(stroke([(x - w * .8, y + .4), (x - w * .3, y + 1.0), (x + w * .3, y + 1.0), (x + w * .8, y - .4)], 1.2) & b.face, F.sk, 0)
    elif kind == 'pout': b.flat(stroke([(x - w * .5, y + 2.0), (x, y + .2), (x + w * .5, y + 2.0)], 1.7) & b.face, F.sk, 0); b.tone(stroke([(x - 3, y + 5), (x + 3, y + 5)], 1.6) & b.face, -1)


def cheek(F, b, x, y):
    """Smiling with the eyes: the cheek comes up over the lower lid."""
    r = 5.6 * F.eye_big; m = oval(x, y + r + 3.2, r + 2.4, 4.0) & ~b.on(F.hr) & b.face; top = m & ~np.roll(m, 1, 0); b.flat(m & (A.YY < y + r + 1.5), F.sk, 3); b.flat(top, F.sk, 0); b.flat(np.roll(top, 1, 0) & m, F.sk, 3)


def visage(F, b):
    k = F.w / 30; t = F.turn; bw, tilt, arch, thick, tone = F.brow; by = F.brow_y; r = F.brow_r or F.hr
    if F.blush: A.blush(b, F.blush[0], F.blush[1], 92, 20 * k, 4.8, 2.4)
    A.MAN = 0 if F.fem else 1 if F.kid else 2; low = (0, .6, 3.2)[A.MAN]                # a man's eyes are his own (1.25.0), and his brows lie nearer to them
    for sx in (-1, 1):
        x, y = A.to(CX + t + sx * F.eye_dx * k, F.eye_y); kind = F.eyes[1] if isinstance(F.eyes, tuple) and sx > 0 else F.eyes[0] if isinstance(F.eyes, tuple) else F.eyes
        with straight(): A.eye(b, round(x), round(y), F.iris if isinstance(F.iris, str) else F.iris[0 if sx < 0 else 1], kind, F.look, F.lash, F.lid, F.sk, F.eye_big); F.warm and not A.SHUT and not A.MAN and kind == 'soft' and cheek(F, b, round(x), round(y))
        if not F.no_brow: A.brow(b, CX + t + sx * (F.eye_dx + .6) * k, by + (F.brow_up if sx == F.s else 0) + low, r, bw * k, tilt, arch * (1, .8, .7)[A.MAN], thick + (0, 0, .5)[A.MAN], tone)
    A.MAN = 0; nose(F, b)
    if F.beard in (None, 'none', 'stubble', 'chops', 'goatee') and not F.no_mouth: mouth(F, b)
    if F.freckles: Q.freckles(F, b, 10, F.v)
    if F.old: Q.wrinkles(F, b, F.old)
    if F.mole: b.px(CX + F.s * 11 + t, 101, 'ink', 1)


# ==================================================================== somebody, from the back to the front
def covered(F, b, fn, y):
    """Hair under a hat: nothing of it above the line where the hat sits."""
    r, t = b.r.copy(), b.t.copy(); fn(); up = A.YY < y; b.r[up] = r[up]; b.t[up] = t[up]


HAT_LINE = {'straw': 46, 'cap': 48, 'bandana': 46, 'beanie': 54, 'beret': 48, 'wizard': 48, 'toque': 46, 'drover': 48, 'mushroom': 50, 'wrap': 54, 'circlet': 0}


def paint(F, b):
    hair = Q.HAIR[F.hair]; closed = F.hat in CLOSED; ln = HAT_LINE.get(F.hat, 0); pose = F.pose or ()
    def layer(when):
        if closed and when != 'front' or F.hat == 'habit' or F.hat == 'wrap' and when == 'front' and F.hair in ('buns', 'bun', 'afro'): return
        covered(F, b, lambda: hair(F, b, when), ln if not closed else 40) if F.hat else hair(F, b, when)
    A.INKS['white'] = ('petal_white', 2 if F.sk in ('skin_5', 'skin_6') else 3)
    A.place(*pose); layer('back'); A.place()
    if F.behind: F.behind(F, b)
    A.neck(b, F.sk, F.nw, 98 + (F.sy - 122) * .5, F.sy + 4); Q.OUTFITS[F.outfit](F, b)
    if F.deck: Q.cardbox(F, b)
    if F.patch: Q.patch(F, b, F.patch if isinstance(F.patch, str) else F.scarf or 'leather')
    if F.neck: t = F.trim; F.trim = F.furr or t; Q.NECKS[F.neck](F, b); F.trim = t
    if F.over: F.over(F, b)
    if F.cloth and not F.cards: F.cloth(F, b, A.YY > F.sy)
    if not F.closed and (F.outfit != 'dress' or F.holds): Q.gaps(F, b)
    layer('mid'); A.place(*pose)
    A.head(b, F.sk, F.w, F.jaw, F.chin, F.cheeks, True, 74, F.long)
    if F.beard not in (None, 'none') and F.beard not in ('moustache', 'goatee'): Q.BEARDS[F.beard](F, b)
    if F.under: F.under(F, b)
    if closed:                                                         # only what shows in the opening
        r, t = b.r.copy(), b.t.copy(); layer('front'); o = ~poly(Q.M(F, [(20, 108), (30, 92), (31, 68), (24, 50), (0, 42), (-24, 50), (-31, 68), (-30, 92), (-20, 108)], 1)); b.r[o] = r[o]; b.t[o] = t[o]
    else: layer('front')
    if F.hat: Q.HATS[F.hat](F, b)
    visage(F, b)
    if F.beard in ('moustache', 'goatee') and not F.no_beard:
        if F.beard == 'moustache': Q.lip(F, b, 3.5, 6)
        Q.BEARDS[F.beard](F, b)
    if F.earring: Q.earring(F, b, *F.earring)
    if F.glasses: Q.glasses(F, b, F.glasses, F.eye_y, F.eye_dx, F.lens or 0)
    if F.extra: F.extra(F, b)
    A.place()
    if F.cards: A.hold(b, 88, 153, F.glove or F.sk, [(CX - F.sw * .84, F.sy + 22), (CX - F.sw * .98, F.sy + 40), (43, 170)], *F.cards, pattern=lambda q: F.cloth(F, q, A.YY > F.sy) if F.cloth else Q.pattern(F, q, q.arm, F.cards[0], F.weave))


# ==================================================================== who somebody is: the recipe of the figure, their own dice, and what is set by hand
from art360_named import FACE                                        # name: what is set by hand (see the fields in `who`)


def recipes():
    import art92_people as N
    if 'villager_m01' not in N.PEOPLE: N.crowd()
    r = dict(N.PEOPLE); r.update(N.KIDS); r.update(N.FINE); return r


def who(name, o):
    d = np.random.RandomState(zlib.crc32(name.encode()) % (2 ** 31)); c = o['cols']; u = lambda a, z: d.uniform(a, z); pick = lambda *q: q[d.randint(len(q))]
    kid = o['build'] == 'child'; fem = o['build'] in ('f', 'stout_f') or kid and (o['outfit'] == 'dress' or o['hair'] in ('twin', 'braid', 'pony')); stout = 'stout' in o['build']; slim = o['build'] in ('thin', 'tall'); old = o.get('old', 0)
    F = Who(name=name, sk=c['skin'], hr=c['hair'], coat=c.get('coat', 'cloth_brown'), shirt=c.get('shirt'), trim=c.get('trim', 'brass'), scarf=c.get('scarf') or 'cloth_red', hair=o['hair'], beard=o.get('beard'), hat=o.get('hat'), hat_r=c.get('hat', 'straw'), outfit=o['outfit'], neck=o.get('neck'),
            glasses=o.get('glasses'), freckles=o.get('freckles'), deck=o.get('deck'), patch=o.get('patch') and (c.get('scarf') or c.get('legs') or 'leather'), old=old, kid=kid, fem=fem, s=pick(1, -1), v=int(d.randint(6)), turn=0, rnd=d)
    F.w = u(27.6, 30.4) if fem else u(28.6, 31.4); F.jaw = u(.80, .95) if fem else u(.94, 1.18); F.chin = u(-.5, 2.2); F.cheeks = u(0, .025); F.long = u(-1, 1.5) if fem else u(0, 3)
    if stout: F.w += 2.4; F.cheeks += .035; F.jaw += .08; F.long -= 1
    if slim: F.w -= 1.4; F.long += 1.6; F.cheeks -= .02
    F.sw = {'a': 57, 'f': 50, 'thin': 51, 'stout': 66, 'stout_f': 61, 'tall': 55, 'child': 42}[o['build']] + u(-1.5, 1.5); F.sy = 122.0; F.slope = u(8, 12) + (2 if slim else 0); F.nw = {'stout': 14, 'stout_f': 12.5, 'a': 11.5, 'tall': 10.5, 'thin': 9.6}.get(o['build'], 10)
    F.eyes = {'round': 'soft'}.get(o.get('eyes'), o.get('eyes')) or (pick('soft', 'soft', 'soft', 'soft', 'narrow') if fem else pick('soft', 'soft', 'narrow')); F.eye_dx = u(14.4, 16.2); F.eye_y = 82.0; F.eye_big = u(.92, 1.0) if fem else u(.86, .95); F.iris = IRIS.get(c.get('eye', 'cloth_brown'), 'dirt'); F.look = pick((0, 0), (0, 0), (1, 0), (-1, 0), (0, 1)); F.lash = pick(1, 1.5, 2) if fem else 0
    F.lid = 'hair_black' if F.hr in ('hair_black', 'wood_dark', 'hair_brown', 'hair_gray', 'salt', 'cloth_pink') else 'hair_brown'; F.turn = pick(-1.5, -1, 0, 0, 1, 1.5)
    F.brow = (u(6, 7.4), u(-.5, .5), u(1.4, 2.4), u(2.0, 2.8) if fem else u(2.8, 4.0), 1); F.brow_y = 71 if not F.hat else 72; F.brow_up = pick(0, 0, 0, 0, -1); F.brow_r = None
    if F.hr == F.sk or F.hair == 'bald' and F.hr == 'salt': F.brow_r = F.hr
    F.nose = (pick('button', 'button', 'up', 'long', 'broad') if fem else pick('button', 'long', 'broad', 'hook', 'button'), u(.85, 1.05) if fem else u(1.0, 1.3)); F.nose_y = 92.0 + F.long * .4; F.mouth = (pick('smile', 'smile', 'smile', 'smirk', 'lips', 'smile') if fem else pick('smile', 'smile', 'smirk', 'flat', 'smile'), u(7.0, 8.8)); F.mouth_y = 100.0 + F.long * .7
    F.lips = pick(None, ('petal_red', 1), ('berry' if 'berry' not in c.values() else 'petal_red', 2), ('clay' if 'clay' not in c.values() else 'rust', 2)) if fem and not kid else None
    F.blush = {'skin_1': ('magic_red', 4), 'skin_2': ('leaf_red', 4), 'skin_3': ('rust', 3), 'skin_hobgoblin': ('leaf_red', 2)}.get(F.sk) if (fem or kid) else None; d.rand()      # (a man's cheeks are left alone, unless FACE says so)
    F.weave = pick(None, None, None, 'stripes', 'thin', 'check', 'dots', 'figure'); F.band = c.get('shirt') or 'cloth_white'
    if F.hat == 'straw': F.band = c.get('scarf') or c.get('coat') or 'cloth_red'
    if F.band == F.hat_r: F.band = 'fur_cream' if F.hat_r != 'fur_cream' else 'cloth_white'
    F.earring = pick(None, ('gold', 0), ('gold', 1), ('silver', 0), ('gold', 2, 'petal_red')) if fem and not kid and F.hat not in CLOSED and F.hair not in ('long', 'wavy', 'bob', 'curly', 'locs') else None
    F.pose = (np.radians(pick(-3.5, -2, 0, 0, 2, 3.5)),); F.mole = fem and d.rand() < .14 and name not in FACE; F.warm = name not in FACE and d.rand() < .4 and F.mouth[0] in ('smile', 'teeth')
    if old: F.eye_big *= .95; F.blush = F.blush if d.rand() < .5 else None
    if kid: F.w = u(29, 31); F.jaw = u(.95, 1.05); F.chin = 0; F.cheeks = u(.03, .05); F.long = -3; F.eye_big = 1.02; F.eyes = pick('soft', 'soft'); F.eye_y = 84.0; F.eye_dx = 15.4; F.nose = ('up', .8); F.nose_y = 92.0; F.mouth = (pick('smile', 'smile', 'smirk', 'smile'), 6.6); F.mouth_y = 98.6; F.brow = (5.6, 0, 2.0, 2.4, 1); F.brow_y = 72; F.sy = 134.0; F.slope = 12; F.nw = 8.6; F.pose = (np.radians(pick(-4, -2, 2, 4)), 0, 11, .97)
    F.update(FACE.get(name, {})); F.update(o.get('face', {}))
    F.holds = F.cards is not None
    if F.eyes == 'lashes': F.eyes = 'soft'
    if F.blush: F.blush = {('skin_1', 'leaf_red'): ('magic_red', 4), ('skin_3', 'leaf_red'): ('rust', 3)}.get((F.sk, F.blush[0]), F.blush)      # quiet: a checkerboard of two colors far apart looks like a doll's cheek
    F.eyes = {'round': 'soft', 'wide': 'soft'}.get(F.eyes, F.eyes) if isinstance(F.eyes, str) else F.eyes; F.mouth = ({'grin': 'teeth', 'laugh': 'teeth', 'gap': 'teeth'}.get(F.mouth[0], F.mouth[0]), min(F.mouth[1], 9.0)); F.brow_up = max(F.brow_up, -1.5); F.eye_big = min(F.eye_big, 1.02)      # nobody stares, gapes or mugs
    assert not (fem and F.beard not in (None, 'none')), name + ': a woman with a beard'; assert fem or kid or F.hair not in ('pony', 'twin', 'bun', 'buns', 'braid', 'pigtails', 'bob') , name + ': a man with a hairstyle that reads as a woman\'s'      # the player's word, 1.25.0
    return F


def bust(name, o=None, shut=False):
    o = o or recipes()[name]; A.SHUT = shut; b = A.Bust(); F = who(name, o); paint(F, b); A.SHUT = False; return b.image()


def small(name, o=None, scale=.44, ox=11, oy=2, px=64):
    """The same person on fewer pixels: drawn again, not made smaller."""
    o = o or recipes()[name]; A.canvas(scale, ox, oy, px, px); b = A.Bust(); b.hands = False; F = who(name, o); F.cards = None; paint(F, b); im = b.image(); A.canvas(); return im


GROUPS = {'crowd': lambda n: n.startswith('villager'), 'kids': lambda n: n.startswith('child'), 'fine': lambda n: n.startswith(('collector', 'patron')), 'keepers': lambda n: n.startswith('keeper'), 'tavern': lambda n: n.startswith('player'), 'masters': lambda n: n.startswith('master')}


def chosen(args):
    r = recipes(); out = []
    for a in args: out += [n for n in r if n == a or a in GROUPS and GROUPS[a](n)]
    return [n for n in out if not n.startswith('rival')]


def sheet(names, make, scale, cols, path='/tmp/face/look.png'):
    ims = [(n, make(n)) for n in names]; w, h = ims[0][1].size; w *= scale; h *= scale; rows = (len(ims) + cols - 1) // cols; f = ImageFont.load_default(); S = Image.new('RGB', (cols * (w + 4), rows * (h + 14)), (62, 52, 60)); d = ImageDraw.Draw(S)
    for i, (n, im) in enumerate(ims): x, y = i % cols * (w + 4), i // cols * (h + 14); im = im.resize((w, h), 0); S.paste(im, (x, y + 12), im); d.text((x + 3, y), n, font=f, fill=(255, 255, 255))
    os.makedirs(os.path.dirname(path), exist_ok=True); S.save(path); print(path, S.size)


def cuts(im):
    """How the two small sizes are cut from somebody's full picture: head and shoulders at 64, the head at 32, with all of the hat and the hair in it. [scale, x, y, size, the end of the name]"""
    a = np.array(im)[..., 3] > 0; top = int(np.nonzero(a.any(1))[0][0]); xs = np.nonzero(a[:92].any(0))[0]; half = max(CX - xs[0], xs[-1] + 1 - CX)
    k = min(.5, 31.4 / half); k2 = min(.34, 15.6 / half, 32 / (124.0 - top)); return ((k, CX - 32 / k, max(0, top - 3), 64, ''), (k2, CX - 16 / k2, max(0, top - 2), 32, '_s'))


def install(names):
    """Writes everybody's pictures: whole, with their eyes shut, and the two small sizes."""
    out = PATH('assets/busts'); os.makedirs(out, exist_ok=True); r = recipes()
    for n in names:
        im = Image.new('RGBA', (168, 352)); o = bust(n, r[n]); im.paste(o, (0, 0)); im.paste(bust(n, r[n], True), (0, 176)); im.save(os.path.join(out, n + '.png'))
        for k, x, y, px, tag in cuts(o): small(n, r[n], k, x, y, px).save(PATH('assets/portraits/%s%s.png' % (n, tag)))
    print('faces:', len(names))


def install_rivals():
    """The eleven who play for the travel tools have a sheet of their own (art350_rivals.py); their small pictures are the same drawings."""
    keep = dict(A.INKS); A.INKS.update({'shade': ('cloth_gray', 4), 'glint': ('cloth_white', 4), 'mouth': 'berry', 'teeth': ('cloth_white', 3), 'white': ('petal_white', 3)})
    for z in A.ZONES:
        for k, x, y, px, tag in cuts(A.bust(z)): A.small(z, k, x, y, px).save(PATH('assets/portraits/rival_%s%s.png' % (z, tag)))
    A.INKS.update(keep); print('rivals:', len(A.ZONES))


def tops():
    """data/busts.json: how far down each picture begins, for Bust (src/bust.gd): hats and buns need the room, a bare head does not."""
    out = {}; d = PATH('assets/busts')
    for f in sorted(os.listdir(d)):
        if f.endswith('.png'): out[f[:-4]] = Image.open(os.path.join(d, f)).crop((0, 0, 168, 176)).getbbox()[1]
    riv = Image.open(PATH('assets/ui/rivals.png'))
    for i, z in enumerate(A.ZONES): out['rival_' + z] = riv.crop((i * 168, 0, i * 168 + 168, 176)).getbbox()[1]
    json.dump(out, open(PATH('data/busts.json'), 'w'), separators=(',', ':')); print('tops:', len(out))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'look': one = '--one' in a; ns = chosen([x for x in a[1:] if x != '--one']); sheet(ns, bust, 1 if one else 2, 8 if one else 4)
    elif a and a[0] == 'small': sheet(chosen(a[1:]), small, 3, 8)
    elif a == ['rivals']: install_rivals()
    else: install(chosen(a) if a else [n for n in recipes() if not n.startswith('rival')]); a or install_rivals(); tops()
