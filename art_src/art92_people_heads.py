# 0.92.0 (round 2): heads, faces, hair, beards, hats and helms for TCG Hero's people (see art92_people_kit.py).
# Chibi proportions in the manner of Core Keeper: the head is the character, about 45% of the figure. The head is a 14 x 13 box (front and
# back; side on 13 wide and a nose), placed by its top-left corner (hx, hy). The bare head and the face are drawn pixel by pixel; hair,
# beards, hats and helms are drawn as lit shapes in head-box units (rendered with the kit's Canvas, so each tone is a clean shape), with a
# highlight band across the crown and dark lines between clumps, so every style reads from its outline alone.
# Views: 'f' toward you, 's' side on (facing right; the game mirrors it), 'b' away from you.
from art92_people_kit import *

HW, HH = 14, 13                     # the head box
LOW = 7                             # head rows from here down show under a helm or a hat that covers the crown ('_low' hair)

# ------------------------------------------------------------------ bare heads
HEAD = {
 'f': (0, 0, [
  "....333322....",
  "..3344433322..",
  ".334443333322.",
  "33443333333222",
  "33433333333222",
  "33333333332222",
  "33333333322222",
  "33333333222221",
  "33333332222221",
  "33333322222221",
  ".233322222221.",
  "..2222222221..",
  "....222211....",
 ]),
 's': (0, 0, [
  "....3333322...",
  "..33444333332.",
  ".334443333333.",
  "3344333333333.",
  "3343333333333.",
  "3333333333333.",
  "3333333333333.",
  "3333333333333.",
  "23333333333333",
  "23333333333333",
  ".23333333332..",
  "..223333332...",
  "....2223322...",
 ]),
 'b': (0, 0, [
  "....333322....",
  "..3344433322..",
  ".334443333322.",
  "33443333333222",
  "33433333333222",
  "33333333332222",
  "33333333322222",
  "23333333222221",
  "22333332222221",
  "22233322222211",
  ".222222222221.",
  "..2222222221..",
  "....222211....",
 ]),
}
EARS = {'f': [(-1, 7, (3, 2)), (14, 7, (2, 1))], 's': [(5, 6)], 'b': [(-1, 7, (3, 2)), (14, 7, (2, 1))]}


JAW = {      # 1.1.2: the last three rows of the head, front and back: a man's jaw is square, a woman's chin is small. 1.27.0: the shape of the face is chosen: the oval is what
    # everybody has, `_bare` the least of them all, which the hero's bodies are drawn with: the shapes are laid over it (a layer can add to a head, not take from it)
    'm': {'f': [".2333222222221", ".2222222222211", "...22222211..."], 'b': [".2222222222221", ".2222222222211", "...22222111..."]},
    'f': {'f': ["..3332222221..", "...22222221...", ".....2221....."], 'b': ["..2222222221..", "...22222211...", ".....2211....."]},
    'm_bare': {'f': ["..3332222221..", "...22222221...", ".....2221....."], 'b': ["..2222222221..", "...22222211...", ".....2211....."]},
    'm_round': {'f': [".2333222222221", "..22222222211.", ".....2221....."], 'b': [".2222222222221", "..22222222211.", ".....2211....."]},
    'm_square': {'f': [".2333222222221", ".2222222222221", ".2222222222211"], 'b': [".2222222222221", ".2222222222211", ".2222222222111"]},
    'm_long': {'f': [".2333222222221", ".2222222222211", "..2222222211..", "....222211...."], 'b': [".2222222222221", ".2222222222211", "..2222222111..", "....222111...."]},
    'm_pointed': {'f': ["..3332222221..", "...22222221...", ".....2221.....", "......21......"], 'b': ["..2222222221..", "...22222211...", ".....2211.....", "......11......"]},
    'm_full': {'f': ["22333222222221", "22222222222211", "..222222222211"], 'b': ["22222222222221", "22222222222211", "..222222222111"]},
    'f_bare': {'f': ["..3332222221..", "....222221....", "......21......"], 'b': ["..2222222221..", "....222211....", "......11......"]},
    'f_round': {'f': [".2333222222221", "..22222222211.", ".....2221....."], 'b': [".2222222222221", "..22222222211.", ".....2211....."]},
    'f_square': {'f': [".2333222222221", "..22222222211.", "...22222221..."], 'b': [".2222222222221", "..22222222211.", "...22222211..."]},
    'f_long': {'f': ["..3332222221..", "..2222222211..", "...22222211...", ".....2221....."], 'b': ["..2222222221..", "..2222222211..", "...22222111...", ".....2211....."]},
    'f_pointed': {'f': ["..3332222221..", "....222221....", "......21......"], 'b': ["..2222222221..", "....222211....", "......11......"]},
    'f_full': {'f': [".2333222222221", ".2222222222211", "...22222211..."], 'b': [".2222222222221", ".2222222222211", "...22222111..."]},
}
FACES = ['oval', 'round', 'square', 'long', 'pointed', 'full']


def jaw_of(o, fem, child):
    """Which lower face somebody has: the hero's is chosen (o['face']: a shape, or 'bare'), everybody else's goes by their build."""
    if child: return None
    k = 'f' if fem else 'm'; s = o.get('face') if isinstance(o.get('face'), str) else None; return k if s in (None, 'oval') else k + '_' + s


def head(fig, view, hx, hy, depth=10, ears=True, bald=False, jaw=None):
    ox, oy, tpl = HEAD[view]
    if jaw in JAW and view in JAW[jaw]: tpl = list(tpl[:-3]) + JAW[jaw][view]
    m = fig.blit(tpl, hx + ox, hy + oy, 'skin', depth=depth)
    if ears:
        for e in EARS[view]:
            if view == 's':                                            # side on: a C-shaped ear on the cheek
                ex, ey = e; fig.put(hx + ex, hy + ey, 'skin', 2); fig.put(hx + ex + 1, hy + ey, 'skin', 2); fig.put(hx + ex, hy + ey + 1, 'skin', 1); fig.put(hx + ex + 1, hy + ey + 2, 'skin', 2); fig.put(hx + ex, hy + ey + 2, 'skin', 2)
            else:
                ex, ey, tt = e
                for k, t in enumerate(tt): fig.put(hx + ex, hy + ey + k, 'skin', t); m[hy + ey + k, hx + ex] = True
    if bald and view != 's':                                           # a bare scalp shines
        for (x, y) in ((4, 1), (5, 1), (3, 2), (4, 2)): fig.put(hx + x, hy + y, 'skin', 4)
    elif bald: fig.put(hx + 5, hy + 1, 'skin', 4); fig.put(hx + 6, hy + 1, 'skin', 4); fig.put(hx + 4, hy + 2, 'skin', 4)
    return m


EY = 6                        # 1.1.2: the row of the eyes' lids, in head-box units (it was 7: the face had no room between the eyes and the mouth)


def is_fem(o): return (o or {}).get('build', 'a') in ('f', 'stout_f')


# 1.27.0: the eyes anew. (They had the white on the outside and a black pupil against the nose: everybody squinted.) Each is six columns by up to five rows, from the outer corner to the
# nose; the third column is the first of the eye's three, the second row its lid. K the lid, W the white or the light in it, w a white in the shade, 0 to 3 the iris from dark to
# light, s the skin in the shade. The eye on our right is the same, turned over. Then side on: four columns, facing right.
EYES_ALL = ['round', 'wide', 'narrow', 'sleepy', 'sharp', 'gentle', 'deep', 'small', 'lashes']
EYE_F = {
 'f': {'round': ['......', '.KKKK.', '..1W1.', '..232.'], 'wide': ['..KKK.', '.K1W1.', '..121.', '..232.'], 'narrow': ['......', '.K....', '..KKKK', '..W12.'], 'sleepy': ['......', '..sss.', '.KKKK.', '...22.'], 'sharp': ['K.....', '.KKK..', '..W1K.', '...32.'],
       'gentle': ['......', '...KK.', '.KKW1.', '..w32.'], 'deep': ['..sss.', '.KKKK.', '..K1W.', '...32.'], 'small': ['......', '..KKK.', '...1..', '...2..'], 'lashes': ['K.....', '.KKKK.', 'K.1W1.', '..232.'], 'shut': ['......', '......', '.K..K.', '..KK..']},
 'm': {'round': ['......', '...KK.', '...W1.', '...32.'], 'wide': ['......', '..KKK.', '..1W1.', '..232.'], 'narrow': ['......', '......', '..KKK.', '..W1s.'], 'sleepy': ['......', '..sss.', '..KKK.', '...22.'], 'sharp': ['......', '..KK..', '..W1K.', '...32.'],
       'gentle': ['......', '...KK.', '..KW1.', '...32.'], 'deep': ['..sss.', '..KKK.', '...W1.', '...s..'], 'small': ['......', '......', '...K..', '...K..'], 'lashes': ['......', '..KKK.', '..KW1.', '...32.'], 'shut': ['......', '......', '..K.K.', '...K..']},
 'k': {'round': ['......', '..KKK.', '..1W1.', '..232.'], 'narrow': ['......', '......', '..KKK.', '..W1..'], 'sleepy': ['......', '..sss.', '..KKK.', '...22.']}}
EYE_S = {
 'f': {'round': ['....', 'KKK.', '.W1.', '.32.'], 'wide': ['.KK.', 'KW1.', '.12.', '.32.'], 'narrow': ['....', 'K...', '.KK.', '.W1.'], 'sleepy': ['....', '.ss.', 'KKK.', '.22.'], 'sharp': ['K...', '.KK.', '.W1.', '..2.'],
       'gentle': ['....', '.KK.', 'KW1.', '..2.'], 'deep': ['.ss.', 'KKK.', '.K1.', '..2.'], 'small': ['....', '.KK.', '..1.', '..2.'], 'lashes': ['K...', '.KK.', 'KW1.', '.32.'], 'shut': ['....', '....', 'K.K.', '.K..']},
 'm': {'round': ['....', '.KK.', '.W1.', '..2.'], 'wide': ['....', '.KK.', '.W1.', '.32.'], 'narrow': ['....', '....', '.KK.', '.W1.'], 'sleepy': ['....', '.ss.', '.KK.', '..2.'], 'sharp': ['....', 'KK..', '.WK.', '..2.'],
       'gentle': ['....', '..K.', '.K1.', '..2.'], 'deep': ['.ss.', '.KK.', '.W1.', '....'], 'small': ['....', '....', '..K.', '..K.'], 'lashes': ['....', 'KKK.', '.W1.', '..2.'], 'shut': ['....', '....', '.K.K', '..K.']},
 'k': {'round': ['....', '.KK.', '.W1.', '.32.'], 'narrow': ['....', '....', '.KK.', '.W1.'], 'sleepy': ['....', '.ss.', '.KK.', '..2.']}}
# the brows: rows from three above the lid down to the one over it; h dark, H lighter, m the hair's own middle tone. Columns as the eyes'
BROWS_ALL = ['natural', 'thin', 'thick', 'straight', 'arched', 'stern', 'worried']
BROW_F = {'f': {'natural': ['......', '...HH.', '..H...'], 'thin': ['......', '...mm.', '......'], 'thick': ['......', '..HHH.', '..HHH.'], 'straight': ['......', '..HHHH', '......'], 'arched': ['...H..', '..H.H.', '......'], 'stern': ['......', '..HH..', '....H.'], 'worried': ['....H.', '...H..', '..H...']},
          'm': {'natural': ['......', '..hhh.', '......'], 'thin': ['......', '...HH.', '......'], 'thick': ['......', '.hhhh.', '..hhh.'], 'straight': ['......', '..hhhh', '......'], 'arched': ['...h..', '..h.hh', '......'], 'stern': ['......', '..hh..', '...hh.'], 'worried': ['....h.', '..hh..', '.h....']}}
BROW_S = {'natural': (0, 0, 0), 'thin': (None, 0, 0), 'thick': (0, 0, 0), 'straight': (0, 0, 0), 'arched': (0, -1, 0), 'stern': (0, 0, 1), 'worried': (1, 0, -1)}      # side on: how much lower each of its three pixels lies
NOSES_ALL = ['button', 'small', 'straight', 'long', 'broad', 'hooked', 'upturned']
NOSE_F = {'button': ((7, 9, 1),), 'small': ((7, 9, 2),), 'straight': ((7, 8, 1), (7, 9, 1)), 'long': ((7, 7, 1), (7, 8, 1), (6, 9, 1), (7, 9, 1)), 'broad': ((5, 9, 1), (6, 9, 1), (7, 9, 1), (8, 9, 1)), 'hooked': ((7, 7, 1), (8, 8, 1), (7, 9, 0)), 'upturned': ((6, 8, 4), (7, 8, 1), (6, 9, 1))}
MOUTHS_ALL = ['smile', 'calm', 'smirk', 'full', 'small', 'grin', 'frown']
MOUTH_F = {'smile': ((4, 10, 's'), (5, 11, 's'), (6, 11, 'M'), (7, 11, 'M'), (8, 11, 's'), (9, 10, 's')), 'calm': ((5, 11, 's'), (6, 11, 'M'), (7, 11, 'M'), (8, 11, 's')), 'smirk': ((6, 11, 'M'), (7, 11, 'M'), (8, 11, 'd'), (9, 10, 'd')),
           'full': ((6, 10, 'U'), (7, 10, 'U'), (5, 11, 'M'), (6, 11, 'M'), (7, 11, 'M'), (8, 11, 'M')), 'small': ((6, 11, 'M'), (7, 11, 'M')), 'grin': ((5, 10, 'd'), (6, 10, 'W'), (7, 10, 'W'), (8, 10, 'd'), (6, 11, 'd'), (7, 11, 'd')), 'frown': ((5, 11, 's'), (6, 10, 'M'), (7, 10, 'M'), (8, 11, 's'))}
MOUTH_S = {'smile': ((12, 11, 'M'), (11, 11, 'M'), (10, 10, 's')), 'calm': ((12, 11, 'M'), (11, 11, 's')), 'smirk': ((12, 11, 'M'), (11, 10, 'd')), 'full': ((12, 11, 'M'), (11, 11, 'M'), (12, 10, 'U')), 'small': ((12, 11, 'M'),), 'grin': ((12, 11, 'W'), (11, 11, 'W'), (10, 10, 's')), 'frown': ((12, 11, 'M'), (11, 11, 'M'), (10, 12, 's'))}
MARKS_ALL = ['plain', 'rosy', 'freckles', 'mole', 'scar', 'nosescar', 'lines', 'paint', 'bandage']
FEATS = ('eyes', 'brows', 'nose', 'mouth', 'marks')


def face(fig, view, hx, hy, expr='', age=0, o=None):
    """Eyes, brows, a nose's shade, a mouth, cheeks. expr: '' calm, 'squint' hurt, 'grit' straining. o: the person: build, and the shapes of the tables above by
    'eyes', 'brows', 'nose', 'mouth' and 'marks'; 'feats' (the hero's layers): which of these to draw at all."""
    if view == 'b': return
    o = o or {}; ink = 'ink'; ey = EY; fem = is_fem(o); child = o.get('build') == 'child'; k = 'k' if child else 'f' if fem else 'm'; feats = o.get('feats', FEATS)
    brow_c = 'hair' if o.get('hair', 'short') != 'bald' or o.get('beard', 'none') != 'none' else 'skin'
    shape = 'sleepy' if age >= 2 and 'eyes' not in o else o.get('eyes', 'round'); T = EYE_F[k] if view == 'f' else EYE_S[k]; rows = T.get(shape, T['round']); y0 = hy + ey - 1
    legend = {'K': (ink, 1), 'W': ('petal_white', 4), 'w': ('petal_white', 3), '0': ('eye', 0), '1': ('eye', 1), '2': ('eye', 2), '3': ('eye', 3), 's': ('skin', 1)}
    def lay(rows, y, leg):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch == '.': continue
                if view == 'f': fig.put(hx + i, y + j, *leg[ch]); fig.put(hx + 13 - i, y + j, *leg[ch])      # (the eye's first column is hx + 2; the other eye is the same, turned over)
                else: fig.put(hx + 8 + i, y + j, *leg[ch])
    if 'eyes' in feats:
        if expr == 'squint': lay(['..K...', '..KKK.'] if view == 'f' else ['.K..', '.KK.'], y0 + 1, legend)      # shut tight against a blow
        else: lay(rows, y0, legend)
    if 'brows' in feats and not child or 'brows' in feats and view == 'f':
        kind = o.get('brows', 'natural'); up = -1 if shape == 'wide' and fem else 1 if shape == 'deep' and not fem else 0; tones = {'h': (brow_c, 0), 'H': (brow_c, 1), 'm': (brow_c, 2)}
        if expr == 'grit': kind = 'stern' if kind != 'thick' else kind
        if expr == 'squint': kind = 'worried' if kind != 'thick' else kind; up = 0
        if view == 'f': lay(BROW_F['m' if k == 'm' else 'f'].get(kind, BROW_F['f']['natural']), hy + ey - 3 + up, tones)
        else:
            t = 'm' if kind == 'thin' else 'H' if k != 'm' else 'h'
            for i, d in enumerate(BROW_S[kind]):
                if d is None: continue
                fig.put(hx + 9 + i, hy + ey - 2 + up + d, *tones[t])
                if kind == 'thick': fig.put(hx + 9 + i, hy + ey - 1 + up + d, *tones[t])
    if o.get('glasses'):                                               # round spectacles: a ring round each eye, a bridge between
        g = o['glasses']; y = hy + ey
        for (ex, right) in ([(2, False), (9, True)] if view == 'f' else [(9, True)]):
            x0 = hx + ex; w = 3 if view == 'f' else 2
            for dx in range(w): fig.put(x0 + dx, y - 1, g, 3); fig.put(x0 + dx, y + 3, g, 3)
            for dy in range(3): fig.put(x0 - 1, y + dy, g, 3); fig.put(x0 + w, y + dy, g, 3)
            if view == 'f' and not right:
                for bxx in range(x0 + w + 1, hx + 8): fig.put(bxx, y, g, 3)
    mk = o.get('marks', 'rosy' if fem or child else 'plain'); lips = {'M': (('skin', 5) if o.get('cols') else ('lip', 1)) if fem and not child else ('skin', 0), 'd': ('skin', 0), 's': ('skin', 1), 'W': ('petal_white', 4)}; lips['U'] = ('lip', 0) if lips['M'][0] == 'lip' else ('skin', 0)
    if lips['M'] == ('skin', 0) and o.get('mouth') == 'full': lips['M'] = ('skin', 1)
    if view == 'f':
        if 'nose' in feats:
            for (x, y, t) in NOSE_F[o.get('nose', 'button' if fem or child else 'straight')]: fig.put(hx + x, hy + y, 'skin', t)
        if 'mouth' in feats:
            if expr == 'grit': fig.put(hx + 5, hy + 11, ink, 1); fig.put(hx + 6, hy + 11, 'petal_white', 4); fig.put(hx + 7, hy + 11, 'petal_white', 4); fig.put(hx + 8, hy + 11, ink, 1)
            else:
                for (x, y, c) in MOUTH_F[o.get('mouth', 'calm' if not (fem or child) else 'small')]: fig.put(hx + x, hy + y, *lips[c])
        if 'marks' in feats:
            if o.get('blush', True) and mk not in ('plain', 'lines', 'paint') and ('marks' not in o or mk == 'rosy'):
                for (x, y) in ((1, 9), (2, 9), (11, 9), (12, 9)) if fem or child or 'marks' in o else ((1, 9), (12, 9)): fig.put(hx + x, hy + y, 'skin', 5)   # cheeks (step 5 of skin: its blush)
            if o.get('freckles') and 'marks' not in o:
                for (x, y) in ((3, 9), (10, 9), (2, 10), (11, 10)): fig.put(hx + x, hy + y, 'skin', 1)
            if mk == 'freckles':
                for (x, y) in ((1, 9), (3, 9), (2, 10), (4, 10), (9, 10), (10, 9), (11, 10), (12, 9)): fig.put(hx + x, hy + y, 'skin', 1)
            if mk == 'scar':                                           # an old scar down through the brow on our right and onto the cheek
                for (x, y, tt) in ((12, 3, 4), (12, 4, 0), (12, 5, 4), (12, 9, 4), (12, 10, 0), (11, 11, 4)): fig.put(hx + x, hy + y, 'skin', tt)
            if mk == 'nosescar':
                for (x, y, tt) in ((5, 8, 0), (6, 8, 0), (7, 8, 0), (8, 8, 0), (5, 7, 4), (8, 7, 4)): fig.put(hx + x, hy + y, 'skin', tt)
            if mk == 'mole': fig.put(hx + 10, hy + 10, ink, 1)
            if mk == 'paint':
                for (x, y) in ((1, 9), (2, 9), (3, 9), (2, 10), (3, 10), (10, 9), (11, 9), (12, 9), (10, 10), (11, 10)): fig.put(hx + x, hy + y, 'scarf', (3 if y == 9 else 1) if x < 7 else (2 if y == 9 else 1))
            if mk == 'bandage':
                for (x, y, tt) in ((9, 10, 3), (10, 9, 4), (10, 10, 4), (11, 9, 4), (12, 9, 3)): fig.put(hx + x, hy + y, 'fur_cream', tt)
            if age >= 1 or mk == 'lines':
                for (x, y) in ((1, 7), (12, 7), (5, 3), (8, 3)) if mk != 'lines' else ((1, 8), (12, 8), (5, 3), (6, 3), (7, 3), (8, 3), (4, 10), (9, 10)): fig.put(hx + x, hy + y, 'skin', 1)      # lines at the eyes and on the brow
    else:
        if 'nose' in feats: fig.put(hx + 12, hy + 10, 'skin', 1)       # under the nose
        if 'mouth' in feats:
            if expr == 'grit': fig.put(hx + 12, hy + 11, ink, 1); fig.put(hx + 11, hy + 11, 'petal_white', 4)
            else:
                for (x, y, c) in MOUTH_S[o.get('mouth', 'calm')]: fig.put(hx + x, hy + y, *lips[c])
        if 'marks' in feats:
            if o.get('blush', True) and mk not in ('plain', 'lines', 'paint') and ('marks' not in o or mk == 'rosy'): fig.put(hx + 9, hy + 9, 'skin', 5); fig.put(hx + 10, hy + 9, 'skin', 5)
            if (o.get('freckles') and 'marks' not in o) or mk == 'freckles': fig.put(hx + 10, hy + 9, 'skin', 1); fig.put(hx + 8, hy + 10, 'skin', 1); fig.put(hx + 11, hy + 10, 'skin', 1)
            if mk == 'scar':
                for (x, y, tt) in ((8, 3, 4), (8, 4, 0), (8, 9, 4), (8, 10, 0), (9, 11, 4)): fig.put(hx + x, hy + y, 'skin', tt)
            if mk == 'nosescar': fig.put(hx + 12, hy + 7, 'skin', 0); fig.put(hx + 11, hy + 7, 'skin', 0)
            if mk == 'mole': fig.put(hx + 10, hy + 10, ink, 1)
            if mk == 'paint':
                for (x, y) in ((8, 9), (9, 9), (10, 9), (9, 10), (10, 10)): fig.put(hx + x, hy + y, 'scarf', 3 if y == 9 else 1)
            if mk == 'bandage':
                for (x, y) in ((8, 10), (9, 9), (9, 10), (10, 9)): fig.put(hx + x, hy + y, 'fur_cream', 4 if y == 9 else 3)
            if age >= 1 or mk == 'lines': fig.put(hx + 11, hy + 6, 'skin', 1); fig.put(hx + 9, hy + 3, 'skin', 1)


def pointed_ears(fig, view, hx, hy):
    """1.27.0: ears that come to a point, up and out from the head."""
    if view == 's':
        for (x, y, t) in ((5, 6, 3), (4, 5, 3), (3, 4, 2), (2, 3, 2), (4, 6, 2), (3, 5, 1)): fig.put(hx + x, hy + y, 'skin', t)
        return
    for (x, y, t) in ((-1, 7, 3), (-1, 6, 3), (-2, 6, 3), (-2, 5, 3), (-3, 5, 2), (-3, 4, 3), (-1, 8, 2), (-2, 7, 2)):
        fig.put(hx + x, hy + y, 'skin', t); fig.put(hx + 13 - x, hy + y, 'skin', max(1, t - 1))


def ear_rings(fig, view, hx, hy, kind):
    """1.27.0: a stud, a hoop or a drop at each ear, in the metal of the buckles."""
    ex = [(-1, 9), (14, 9)] if view != 's' else [(5, 8)]
    for (x, y) in ex:
        if kind == 'stud': fig.put(hx + x, hy + y, 'trim', 4)
        elif kind == 'hoop': d = -1 if x < 0 or view == 's' else 1; fig.put(hx + x, hy + y, 'trim', 3); fig.put(hx + x + d, hy + y + 1, 'trim', 3); fig.put(hx + x, hy + y + 2, 'trim', 2)
        else: fig.put(hx + x, hy + y, 'trim', 3); fig.put(hx + x, hy + y + 1, 'scarf', 3); fig.put(hx + x, hy + y + 2, 'scarf', 2)


# ------------------------------------------------------------------ shapes: hair, beards and headgear as lit shapes
class Shp:
    """Lit shapes in head-box units for one material, rendered with the kit's Canvas and laid into a Fig as tones of that material."""
    def __init__(s, fig, hx, hy, mat):
        s.fig = fig; s.hx = hx; s.hy = hy; s.mat = mat; s.c = Canvas(fig.w, fig.h, PAL); s.ramp = fig.ramp(mat); s.cuts = None
        s.mi = s.c.material([tuple(c) for c in s.ramp]); s.all = np.zeros((fig.h, fig.w), bool); s.lines = []
    def E(s, cx, cy, rx, ry): return s.c.ellipse(s.hx + cx, s.hy + cy, max(0.6, rx), max(0.6, ry))
    def Pg(s, pts): return s.c.poly([(s.hx + x, s.hy + y) for x, y in pts])
    def R(s, x0, y0, x1, y1): return s.c.rect(s.hx + int(x0), s.hy + int(y0), s.hx + int(x1), s.hy + int(y1))
    def ball(s, m, cx, cy, rx, ry, amb=0.28, k=1.0, base=0.0):
        s.c.sphere(m, s.mi, s.hx + cx, s.hy + cy, rx, ry, amb=amb, k=k, base=base); s.all |= m; return m
    def flat(s, m, light):
        s.c.fill(m, s.mi, light); s.all |= m; return m
    def band(s, m, cx, cy, rx, ry, w=0.22, dl=0.3):
        """A highlight band: an arc across the upper left of a lit shape, the shine of hair or metal."""
        yy, xx = np.mgrid[0:s.fig.h, 0:s.fig.w]; nx = (xx + 0.5 - s.hx - cx) / rx; ny = (yy + 0.5 - s.hy - cy) / ry; d = np.sqrt(nx * nx + ny * ny)
        arc = m & (d > 0.62 - w) & (d < 0.62 + w) & (ny < 0.05) & (nx < 0.45)
        s.c.add(arc, dl)
    def dark(s, m, dl=-0.3): s.c.add(m & s.all, dl)
    def line(s, pts, step=1):
        """A clump line drawn after rendering: a hand-placed dark stroke between locks."""
        s.lines.append((pts, step))
    def lay(s, cuts=(0.34, 0.56, 0.8), only=None, cut=None, depth=12, contour_onto=None):
        img = np.array(s.c.render(steps={s.mi: (list(s.cuts or cuts), 1)}, min_patch=3))      # a shape may carry its own cuts (crystal: mostly mid, a sharp light)
        lut = {tuple(c): i for i, c in enumerate(s.ramp)}
        m = s.all.copy()
        if only is not None: m[:only] = False
        if cut is not None: m[cut:] = False
        for y, x in zip(*np.nonzero(m)):
            t = lut.get(tuple(img[y, x, :3]))
            if t is not None: s.fig.put(x, y, s.mat, t, depth)
        for pts, step in s.lines:
            for (px, py) in line_pts(s.hx + pts[0][0], s.hy + pts[0][1], s.hx + pts[1][0], s.hy + pts[1][1]):
                if 0 <= px < s.fig.w and 0 <= py < s.fig.h and m[py, px]: s.fig.put(px, py, s.mat, step, depth)
        for (dx_, dy_, dt) in getattr(s, 'dots', []):                  # 0.92.11: single pixels a tone up or down (a texture too fine for the renderer's patches)
            px, py = int(s.hx + dx_), int(s.hy + dy_)
            if 0 <= px < s.fig.w and 0 <= py < s.fig.h and m[py, px] and s.fig.m[py, px] == s.mat: s.fig.t[py, px] = max(1, min(4, int(s.fig.t[py, px]) + dt))
        if contour_onto is not None: s.fig.contour(m, s.mat, 0, onto=contour_onto)
        return m


def _face_hole(view):
    """Where the face is, in head-box units: hair never covers it (fringes and swoops are drawn over it on purpose)."""
    return {'f': (7.0, 9.4, 5.7, 5.3), 's': (10.0, 8.8, 4.6, 5.4), 'b': None}[view]


def _crown(h, view, low_nape=10.5, puff=0.0, temple=7.5):
    """The hair's volume over the skull: a little bigger than the head, open where the face is."""
    if view == 'f':
        m = h.E(7.0, 5.2 - puff * 0.3, 8.1 + puff * 0.5, 7.3 + puff * 0.5) & h.R(-3, -8, 17, temple)
    elif view == 's':
        m = h.E(5.9, 5.2 - puff * 0.3, 7.9 + puff * 0.5, 7.2 + puff * 0.5) & (h.R(-4, -8, 9, low_nape) | h.R(-4, -8, 17, 4))
    else:
        m = h.E(7.0, 5.6 - puff * 0.3, 8.1 + puff * 0.5, 7.6 + puff * 0.5) & h.R(-3, -8, 17, low_nape)
    fh = _face_hole(view)
    if fh: m &= ~h.E(*fh)
    return m


def _lit(h, m, view, cx=7.0, cy=4.0, rx=8.5, ry=8.0):
    h.ball(m, cx if view != 's' else cx - 1.0, cy, rx, ry)
    h.band(m, cx if view != 's' else cx - 1.0, cy, rx, ry)


def draw_hair(fig, style, view, hx, hy, swing=0, low=False, part='over'):
    """Draws one hairstyle. part 'over': everything drawn over the head; 'under': what hangs behind the body seen from the front."""
    if style == 'bald' or style is None: return np.zeros((fig.h, fig.w), bool)
    h = Shp(fig, hx, hy, 'hair'); f = view == 'f'; s = view == 's'; b = view == 'b'; sw = swing
    if part == 'under':
        if style in ('long', 'braid', 'pony') and f:
            if style == 'long': h.ball(h.R(-1, 7, 15, 19) & ~h.R(1, 7, 13, 30), 'hair' and 7.0, 10, 9, 10)
            if style == 'pony': h.ball(h.E(14.3, 9.0, 1.8, 4.2), 14.0, 8, 2.5, 5)
            if style == 'braid': pass
            return h.lay(only=hy + LOW if low else None)
        if style in ('wavy', 'locs', 'mullet') and f:                 # 0.92.11: the hair down the back, seen past the neck and shoulders
            if style == 'wavy': h.ball(h.R(-1, 7, 15, 16) & h.E(7.0, 9.0, 8.4, 7.2), 7.0, 10.0, 9.0, 9.0)
            if style == 'locs': h.ball(h.R(-1, 7, 15, 18) & h.E(7.0, 10.0, 8.6, 8.4), 7.0, 10.0, 9.0, 10.0)
            if style == 'mullet': h.ball(h.Pg([(-0.6, 7.0), (14.6, 7.0), (15.6, 13.0), (16.4, 16.0), (13.4, 15.2), (0.6, 15.2), (-2.4, 16.0), (-1.6, 13.0)]), 7.0, 9.0, 9.4, 9.0)
            return h.lay(only=hy + LOW if low else None)
        return np.zeros((fig.h, fig.w), bool)
    if style in ('short', 'messy', 'swept', 'pony', 'braid', 'twin', 'bob', 'long', 'bun', 'curly'):
        puff = {'curly': 2.2, 'messy': 0.7, 'bob': 0.4, 'long': 0.3}.get(style, 0.0)
        crown = _crown(h, view, low_nape={'long': 20, 'bob': 12.5, 'braid': 11}.get(style, 10.5), puff=puff, temple={'bob': 11.5, 'long': 13.0, 'curly': 10.5}.get(style, 7.5))
        _lit(h, crown, view, ry=8.0 + puff)
        if f or s:                                                   # the fringe: locks over the brow, a clump line between each
            if style in ('short', 'pony', 'braid', 'twin'):
                locks = [((0.5, 2.0), (4.5, 2.0), (2.0, 4.6)), ((3.5, 1.5), (8.0, 1.5), (5.2, 4.2)), ((7.0, 1.5), (11.5, 2.0), (9.8, 4.4)), ((10.5, 2.0), (14.0, 3.0), (13.4, 5.6))] if f else \
                        [((6.0, 1.0), (10.0, 1.5), (8.0, 4.2)), ((9.0, 1.5), (12.8, 2.5), (11.8, 4.6))]
                for (a, c, tip) in locks: h.ball(h.Pg([a, c, tip]), 7.0, 3.0, 8.5, 6.5)
                for (a, c, tip) in locks[:-1]: h.line([tip, (tip[0] + 0.6, tip[1] - 3.2)], 1)
            elif style == 'messy':
                locks = [((-0.5, 2.5), (3.5, 2.0), (0.4, 6.0)), ((2.5, 1.5), (7.0, 1.5), (4.4, 4.6)), ((6.0, 1.5), (10.5, 1.5), (8.6, 4.6)), ((9.5, 2.0), (14.5, 2.5), (13.8, 6.0))] if f else \
                        [((5.5, 1.0), (9.5, 1.0), (7.4, 4.6)), ((8.5, 1.5), (13.2, 2.5), (12.6, 5.0))]
                for (a, c, tip) in locks: h.ball(h.Pg([a, c, tip]), 7.0, 3.0, 8.5, 6.5)
                for (a, c, tip) in locks[:-1]: h.line([tip, (tip[0] + 0.5, tip[1] - 3.4)], 1)
                for (bx, by, tx, ty) in ((1.5, 1.0, -1.5, -3.0), (5.0, 0.0, 4.5, -4.2), (9.0, 0.0, 10.5, -4.0), (12.5, 1.5, 15.5, -1.8)) if f else ((0.5, 1.5, -3.0, -2.2), (3.5, 0.0, 2.6, -4.2), (7.0, 0.0, 8.6, -3.8)):
                    h.ball(h.Pg([(bx - 1.6, by + 1.5), (bx + 1.6, by + 1.5), (tx, ty)]), 6.0, 0.0, 8.0, 7.0)          # spikes standing up off the crown
            elif style == 'swept':                                    # a big swoop over one eye
                sm = h.Pg([(0.0, 2.6), (3.0, -1.6), (12.0, -1.4), (15.4, 3.0), (15.0, 9.6), (12.6, 9.2), (9.4, 6.0), (4.4, 3.8), (0.6, 5.0)]) if f else h.Pg([(4.0, 0.0), (12.0, -0.6), (14.8, 3.6), (14.0, 9.0), (11.6, 7.6), (9.6, 4.4), (6.0, 3.0)])      # 1.27.0: down over the eye
                h.ball(sm, 6.0, 0.8, 9.6, 8.0, amb=0.32); h.line([(3.0, 0.8), (13.2, 7.6)] if f else [(7.0, 1.2), (13.0, 7.0)], 1); h.line([(6.0, -0.8), (14.2, 5.0)] if f else [(8.0, -0.2), (13.8, 4.6)], 2)
            elif style in ('bob', 'long'):                            # blunt bangs straight across (bob) or parted (long)
                if style == 'bob': h.ball(h.R(0, 1, 14, 4) & h.E(7.0, 4.0, 7.6, 5.5) if f else h.R(5, 1, 13, 4) & h.E(8.0, 4.0, 6.0, 5.5), 7.0, 2.0, 8.0, 5.0)
                else:
                    h.ball(h.Pg([(0.0, 2.0), (6.8, 1.0), (3.0, 4.4), (0.5, 7.0)]) | h.Pg([(7.2, 1.0), (14.0, 2.0), (13.6, 7.0), (11.0, 4.4)]) if f else h.Pg([(6.0, 1.0), (12.8, 2.5), (12.2, 4.6)]), 7.0, 2.5, 8.5, 6.0)
                    if f: h.line([(7.0, 0.0), (7.0, 2.6)], 1)
                if style == 'bob' and f: h.line([(4.0, 2.0), (4.0, 3.6)], 2); h.line([(9.5, 2.0), (9.5, 3.6)], 1)
            elif style == 'curly':
                for (cx, cy) in ((1.5, 3.0), (5.0, 2.4), (9.0, 2.4), (12.5, 3.0)) if f else ((7.5, 2.4), (11.2, 3.0)):
                    h.ball(h.E(cx, cy, 2.0, 1.9), cx - 0.6, cy - 0.8, 2.4, 2.2)
            elif style == 'bun':
                h.ball(h.Pg([(0.5, 2.5), (6.8, 1.0), (4.0, 3.6), (0.6, 6.0)]) | h.Pg([(7.2, 1.0), (13.5, 2.5), (13.4, 6.0), (10.0, 3.6)]) if f else h.Pg([(6.0, 1.0), (12.8, 2.5), (12.4, 4.6)]), 7.0, 2.5, 8.5, 6.0)
        if style == 'curly':                                          # a cloud of curls: bumps all round the outline
            for (cx, cy, r) in ((-1.0, 3.0, 2.6), (15.0, 3.0, 2.6), (-1.5, 7.5, 2.4), (15.5, 7.5, 2.4), (2.0, -1.4, 2.6), (7.0, -2.0, 2.4), (12.0, -1.4, 2.6), (0.0, 10.5, 2.0), (14.0, 10.5, 2.0)) if (f or b) else \
                               ((-1.5, 3.0, 2.6), (-2.0, 7.5, 2.6), (1.5, -1.4, 2.6), (6.0, -2.0, 2.4), (10.5, -1.2, 2.4), (-0.5, 11.0, 2.2), (3.0, 11.8, 2.0)):
                m = h.E(cx, cy, r, r)
                if f and _face_hole('f'): m &= ~h.E(*_face_hole('f'))
                h.ball(m, cx - 0.8, cy - 0.9, r + 0.6, r + 0.6, amb=0.3); h.dark(h.E(cx + r * 0.45, cy + r * 0.5, r * 0.45, r * 0.4), -0.2)
        if style == 'bun':
            bun = h.E(7.0, -1.6, 3.7, 2.6) if not s else h.E(2.0, -1.2, 3.4, 2.8)
            h.ball(bun, 5.8 if not s else 1.0, -2.8, 4.2, 3.4); h.band(bun, 6.0 if not s else 1.0, -2.2, 3.8, 3.0)
            fig_tie = h.R(5, 0, 9, 1) if not s else h.R(1, 1, 4, 2)
            h_tie = Shp(fig, hx, hy, 'trim'); h_tie.flat(fig_tie & ~h.all | fig_tie, 0.6); h_tie_m = h_tie
        if style == 'pony' and (s or b):                              # the tail: tied high at the back, falling in a curve, swinging as they move
            if s: tail = h.Pg([(1.0, 2.0), (-2.5 - sw * 0.3, 3.5), (-4.0 - sw, 8.0), (-3.4 - sw * 1.2, 12.5), (-1.6 - sw, 13.6), (-1.4 - sw * 0.6, 9.5), (0.5, 6.0), (2.0, 4.0)])
            else: tail = h.Pg([(5.0, 4.0), (9.0, 4.0), (9.6, 9.0), (8.6, 15.5), (7.0, 17.0), (5.4, 15.5), (4.4, 9.0)])
            h.ball(tail, -2.0 if s else 6.0, 5.0, 4.0, 7.0); h.line([(-1.6 - sw * 0.6, 5.0), (-2.6 - sw, 11.0)] if s else [(7.0, 6.0), (7.0, 14.0)], 1)
        if style == 'braid' and (s or b or f):                       # one thick plait: over the shoulder in front, down the back behind
            pts = [(12.6, 8.5), (13.4, 11.0), (13.2, 13.5), (12.8, 16.0)] if f else ([(-0.5 - sw * 0.3, 7.0), (-1.2 - sw * 0.6, 9.6), (-1.0 - sw, 12.2), (-0.6 - sw, 14.6)] if s else [(7.0, 9.0), (7.0, 11.6), (7.0, 14.2), (7.0, 16.6)])
            for i, (x, y) in enumerate(pts): h.ball(h.E(x, y, 1.9 - i * 0.15, 1.5), x - 0.6, y - 0.6, 2.2, 1.8); h.line([(x - 1.2, y + 0.4), (x + 1.0, y - 0.6)], 1)
            ex, ey = pts[-1]
            tie = Shp(fig, hx, hy, 'trim'); tie.flat(tie.E(ex, ey + 1.6, 1.3, 0.8), 0.6); tips = h.E(ex, ey + 3.0, 1.0, 1.2); h.ball(tips, ex, ey + 2.5, 1.5, 1.5)
            h.extra = tie
        if style == 'twin':                                           # two big tails, tied high, standing out to the sides
            for side in ((-1, 1) if (f or b) else (-1,)):
                cx = (-1.8 if side < 0 else 15.8) if (f or b) else -1.6 - sw * 0.5
                tail = h.E(cx, 6.5, 2.4, 3.4) | h.E(cx + (0.4 * side if (f or b) else -0.2 - sw * 0.3), 10.6, 2.0, 2.8)
                h.ball(tail, cx - 0.8, 5.5, 3.0, 5.5); h.line([(cx, 5.5), (cx + 0.3, 12.0)], 1)
        if style == 'long' and (f or b or s):                         # long hair falls past the shoulders
            if f: h.ball((h.R(-1, 6, 2, 19) | h.R(12, 6, 15, 19)) & ~h.E(*_face_hole('f')), 3.0, 8.0, 9.0, 12.0); h.line([(0.5, 9.0), (0.5, 17.5)], 1); h.line([(13.0, 9.0), (13.0, 17.5)], 1)
            elif s: h.ball(h.Pg([(-1.5, 5.0), (5.0, 5.0), (5.0, 12.0), (3.5, 19.0 + sw * 0.0), (-1.8 - sw, 19.0), (-2.0 - sw * 0.5, 12.0)]), 2.0, 8.0, 5.0, 11.0); h.line([(1.0, 9.0), (0.6 - sw * 0.5, 18.0)], 1)
            else: h.ball(h.R(-1, 6, 15, 20) & h.E(7.0, 10.0, 8.6, 11.0), 6.0, 8.0, 9.0, 12.0); h.line([(4.0, 9.0), (4.0, 19.0)], 1); h.line([(10.0, 9.0), (10.0, 19.0)], 1)
        if style == 'bob' and (f or s or b):                          # sides to the jaw, rounded under
            if f: h.ball((h.R(-1, 5, 2, 12) | h.R(12, 5, 15, 12)) & h.E(7.0, 6.0, 8.6, 7.4), 4.0, 6.0, 9.0, 8.0)
            elif s: h.ball(h.Pg([(-2.4, 3.0), (6.0, 3.0), (9.0, 5.0), (8.8, 11.0), (7.6, 13.4), (-0.6, 13.4), (-2.4, 10.0)]), 3.4, 6.0, 8.0, 9.0, amb=0.32); h.line([(5.6, 6.0), (6.0, 12.4)], 1); h.line([(1.6, 6.0), (1.4, 12.4)], 2)      # 1.27.0
            elif b: h.ball(h.E(7.0, 6.5, 8.4, 6.6) & h.R(-2, 6, 16, 14), 6.0, 6.0, 9.0, 8.0)
        if b and style in ('short', 'messy', 'swept', 'pony', 'braid', 'twin', 'bun'):
            h.line([(5.0, 2.0), (4.4, 8.0)], 2); h.line([(9.0, 2.0), (9.6, 8.0)], 1)
    elif style in NEW_HAIR:                                           # 0.92.11: twelve more, each with an outline of its own
        _new_hair(fig, h, style, view, sw, hx, hy, low)
    elif style in HAIR_112:                                           # 1.1.2: eight more, cut short or worn back
        _hair_112(fig, h, style, view, sw)
    elif style == 'crest':                                            # shaved sides, a tall ridge standing along the top
        sides = h.E(7.0 if not s else 5.9, 5.4, 7.4, 6.6) & h.R(-2, -2, 16, 7 if not s else 9)
        fh = _face_hole(view)
        if fh: sides &= ~h.E(*fh)
        if s: sides &= h.R(-2, -2, 16, 5)                             # 1.17.0: from the side it was a full head of hair: cropped close under the ridge, and the ridge stands up
        h.flat(sides, 0.22)
        if f or b: ridge = h.Pg([(4.6, 2.0), (5.0, -2.4), (6.0, -4.0), (7.0, -4.4), (8.0, -4.0), (9.0, -2.4), (9.4, 2.0)] if f else [(4.6, 7.5), (4.8, -2.4), (6.0, -4.0), (7.0, -4.4), (8.0, -4.0), (9.2, -2.4), (9.4, 7.5)])
        else: ridge = h.Pg([(-2.2, 6.0), (-3.4, 2.6), (-1.6, 2.2), (-2.4, -1.4), (0.2, -0.8), (0.8, -4.0), (3.2, -2.4), (5.4, -4.8), (7.0, -2.6), (10.0, -3.8), (10.6, -1.0), (12.0, 0.4), (9.5, 2.0), (2.0, 1.6), (0.4, 5.6)])
        h.ball(ridge, 5.8, -3.0, 4.0, 5.0); h.band(ridge, 6.0, -2.5, 3.6, 4.5)
        if s:
            for x in (1.5, 4.5, 7.5): h.line([(x, 1.5), (x + 0.6, -2.6)], 1)
    only = hy + LOW if low else None
    m = h.lay(only=only, contour_onto=(fig.m != '') & (fig.m != 'hair') & (fig.m != 'eye') & (fig.m != 'ink') & (fig.m != 'petal_white'))
    if style == 'bun' and not low: h_tie_m.lay()
    if hasattr(h, 'extra'): h.extra.lay(only=only)
    for ex in getattr(h, 'extras', []): ex.lay(only=only)
    if getattr(h, 'shine', None) and not low:                         # a bare crown shines (receding)
        for (x, y) in h.shine: fig.put(hx + x, hy + y, 'skin', 4)
    return m


# ------------------------------------------------------------------ 1.1.2: eight more hairstyles, short cuts and hair worn back
HAIR_112 = ['crew', 'sidepart', 'slick', 'undercut', 'flattop', 'curtains', 'lowpony', 'tousled']


def _hair_112(fig, h, style, view, sw):
    f = view == 'f'; s = view == 's'; b = view == 'b'; fh = _face_hole(view)
    def noface(m): return m & ~h.E(*fh) if fh else m
    def locks(ls, cx=7.0, cy=3.0, rx=8.5, ry=6.5, lines=True):
        for (a, c, tip) in ls: h.ball(h.Pg([a, c, tip]), cx, cy, rx, ry)
        if lines:
            for (a, c, tip) in ls[:-1]: h.line([tip, (tip[0] + 0.5, tip[1] - 2.6)], 1)
    if style == 'crew':                                               # a crew cut: short all over, a straight hairline, a little lift at the front
        if f: m = h.E(7.0, 4.4, 7.7, 6.6) & (h.R(-2, -4, 16, 3) | (h.R(-2, -4, 16, 7) & ~h.R(1, -4, 13, 20))) | h.Pg([(1.5, 3.2), (12.5, 3.2), (11.5, 1.0), (2.5, 1.0)])
        elif s: m = (h.E(5.6, 4.4, 7.5, 6.8) & h.R(-3, -4, 8, 9)) | (h.E(5.6, 4.4, 7.5, 6.8) & h.R(-3, -4, 13, 3))
        else: m = h.E(7.0, 4.8, 7.7, 7.0) & h.R(-2, -4, 16, 9)
        h.ball(m, 5.0, 0.5, 9.0, 8.0, amb=0.26, k=0.9); h.band(m, 6.0, 2.0, 8.0, 7.0, w=0.14, dl=0.2)
        if f:
            for x in (3.5, 6.0, 8.5, 11.0): h.line([(x, 0.6), (x + 0.2, 2.6)], 1)
    elif style == 'sidepart':                                         # neat, parted on one side and combed across. 1.27.0: the parting and the brow under it are seen
        if f:
            m = (h.E(7.0, 4.6, 8.0, 7.0) & h.R(-2, -5, 16, 7)) & ~h.Pg([(3.0, -0.6), (4.0, 1.6), (8.0, 3.0), (12.0, 5.4), (12.2, 9.0), (1.8, 9.0), (1.4, 4.4), (2.2, 1.4)])
            h.ball(m, 6.0, -0.4, 9.0, 7.6, amb=0.3); h.band(m, 7.0, 0.6, 8.0, 6.0, w=0.18, dl=0.32); h.line([(5.4, -1.4), (13.0, 3.6)], 1); h.line([(4.4, 0.4), (11.6, 4.2)], 2)
        elif s:
            m = noface(h.E(5.7, 4.8, 7.8, 7.0) & (h.R(-4, -5, 9, 10) | h.R(-4, -5, 15, 3))) | h.Pg([(6.0, 0.0), (13.4, 0.4), (14.2, 3.6), (12.0, 2.8), (8.0, 2.8)])
            h.ball(m, 4.6, 0.4, 8.6, 8.0, amb=0.3); h.band(m, 5.4, 1.0, 8.0, 7.0, w=0.18, dl=0.3); h.line([(4.0, 0.6), (13.0, 2.6)], 1); h.line([(3.0, 3.2), (8.0, 4.6)], 2)
        else: crown = _crown(h, view, low_nape=10.0); _lit(h, crown, view); h.line([(9.6, -0.8), (9.2, 4.0)], 1); h.line([(4.0, 3.0), (3.6, 8.0)], 2)
    elif style == 'slick':                                            # slicked straight back off a high forehead. 1.27.0: the whole forehead shows
        if f:
            m = (h.E(7.0, 3.6, 7.6, 6.2) & h.R(-2, -5, 16, 7)) & ~h.E(7.0, 6.6, 6.1, 5.4)
            h.ball(m, 6.0, -1.6, 9.0, 7.0, amb=0.34, k=1.1); h.band(m, 6.5, 0.2, 8.0, 5.0, w=0.2, dl=0.36)
            for (x0, x1) in ((3.6, 2.8), (5.6, 5.2), (8.4, 8.8), (10.4, 11.2)): h.line([(x0, -2.0), (x1, 1.0)], 1)
        elif s:
            m = noface((h.E(4.8, 4.2, 7.6, 6.4) & (h.R(-4, -4, 7, 9) | h.R(-4, -4, 11, 2))) | h.E(-0.4, 7.4, 2.8, 3.8))
            h.ball(m, 3.6, -0.4, 9.0, 8.6, amb=0.34, k=1.1); h.band(m, 4.6, 1.4, 8.0, 6.6, w=0.18, dl=0.36)
            for (x0, y0, x1, y1) in ((10.0, 0.2, 2.6, -1.8), (9.0, 1.8, 0.6, 0.8), (6.6, 3.8, -0.8, 4.2), (4.4, 6.4, -1.6, 7.4)): h.line([(x0, y0), (x1, y1)], 1)
        else:
            m = h.E(7.0, 5.0, 7.7, 7.2) & h.R(-2, -4, 16, 11.5)
            h.ball(m, 5.0, 2.0, 9.0, 9.0, amb=0.32); h.band(m, 6.0, 3.0, 8.0, 8.0, w=0.16, dl=0.3)
            for x in (3.6, 7.0, 10.4): h.line([(x, -0.5), (x + (x - 7.0) * 0.1, 9.5)], 1)
    elif style == 'undercut':                                         # shaved at the sides, long on top and pushed over. 1.27.0: the shaved part is seen to be shaved
        sides = noface(h.E(7.0 if not s else 5.9, 5.2, 7.2, 6.4) & h.R(-2, -2, 16, 7 if f else 9))
        h.flat(sides, 0.24)
        if f: top = h.Pg([(1.0, 3.0), (1.6, -1.8), (6.0, -3.9), (12.6, -3.0), (16.4, 0.6), (16.6, 5.4), (15.4, 8.0), (13.2, 5.0), (8.0, 2.8), (3.0, 3.4)])
        elif s: top = h.Pg([(-0.6, 1.2), (1.4, -2.8), (7.0, -4.2), (12.6, -3.2), (15.4, 0.6), (15.2, 5.4), (12.6, 3.0), (6.0, 1.8)])
        else: top = h.E(7.0, 0.0, 7.6, 4.2) & h.R(-1, -5, 15, 3)
        h.ball(top, 5.5, -2.4, 9.6, 6.6, amb=0.34); h.band(top, 6.0, -1.4, 8.6, 5.4, dl=0.32); h.dots = [(xx, yy, 1) for yy in range(2, 10) for xx in range(-2, 16) if (xx + yy) % 2 == 0 and not top[int(h.hy + yy), int(h.hx + xx)]]
        if f: h.line([(3.6, -1.6), (13.0, 3.4)], 1); h.line([(7.6, -3.0), (15.0, 2.6)], 2)
        elif s: h.line([(3.0, -2.2), (12.0, 1.8)], 1); h.line([(6.0, -3.4), (13.8, 0.8)], 2)
    elif style == 'flattop':                                          # cut square and level across the top
        if f: m = h.Pg([(0.0, -2.6), (14.0, -2.6), (14.7, 3.0), (14.5, 7.0), (12.5, 7.0), (12.5, 3.4), (1.5, 3.4), (1.5, 7.0), (-0.5, 7.0), (-0.7, 3.0)])
        elif s: m = noface(h.Pg([(-1.6, -2.6), (12.4, -2.6), (13.0, 3.0), (9.0, 2.6), (8.5, 9.0), (-1.9, 9.0)]))
        else: m = h.Pg([(0.0, -2.6), (14.0, -2.6), (14.8, 3.0), (14.5, 9.0), (-0.5, 9.0), (-0.8, 3.0)])
        h.ball(m, 4.0, -2.0, 10.0, 9.0, amb=0.3); h.flat(m & h.R(-3, -3, 17, -1), 0.86)
        if f or b:
            for x in (3.0, 6.0, 9.0, 12.0): h.line([(x, -0.6), (x, 1.8)], 1)
    elif style == 'curtains':                                         # parted in the middle, a curtain falling to each cheek. 1.27.0: the brow shows between them
        if f:
            hole = h.Pg([(7.0, 0.6), (4.0, 2.6), (2.6, 5.4), (2.2, 9.6), (4.0, 14.0), (10.0, 14.0), (11.8, 9.6), (11.4, 5.4), (10.0, 2.6)])
            m = ((h.E(7.0, 4.8, 8.2, 7.2) & h.R(-2, -5, 16, 7)) | h.Pg([(-1.2, 5.0), (3.4, 4.0), (2.8, 8.0), (1.6, 11.4), (-0.6, 10.0)]) | h.Pg([(15.2, 5.0), (10.6, 4.0), (11.2, 8.0), (12.4, 11.4), (14.6, 10.0)])) & ~hole
            h.ball(m, 5.4, 0.8, 9.4, 9.0, amb=0.3); h.band(m, 6.0, 1.6, 8.6, 7.0, w=0.18, dl=0.3); h.line([(7.0, -2.0), (7.0, 0.4)], 1); h.line([(4.6, 0.0), (0.8, 7.0)], 1); h.line([(9.4, 0.0), (13.2, 7.0)], 1)
        elif s:
            m = noface(h.E(5.7, 4.8, 8.0, 7.2) & (h.R(-4, -5, 9, 11) | h.R(-4, -5, 16, 2))) | h.Pg([(6.0, 0.0), (12.8, 0.6), (12.0, 2.8), (9.4, 4.6), (8.4, 7.6), (8.0, 11.4), (5.6, 10.8), (5.2, 5.0)])
            h.ball(m, 4.4, 1.0, 9.0, 9.0, amb=0.3); h.band(m, 5.4, 1.8, 8.2, 7.4, w=0.18, dl=0.3); h.line([(10.4, 1.4), (7.0, 9.4)], 1); h.line([(4.4, 5.0), (4.0, 9.6)], 2)
        else: crown = _crown(h, view, low_nape=11.6); _lit(h, crown, view); h.line([(7.0, -0.8), (7.0, 6.0)], 1)
    elif style == 'lowpony':                                          # pulled back smooth and tied low at the nape. 1.27.0: off the brow, the end of the tail over a shoulder
        if f:
            m = (h.E(7.0, 4.2, 7.9, 6.7) & h.R(-2, -5, 16, 8)) & ~h.E(7.0, 6.8, 6.0, 4.9)
            h.ball(m, 6.0, -0.8, 9.0, 7.4, amb=0.32); h.band(m, 6.5, 0.8, 8.0, 5.6, w=0.18, dl=0.32)
            for (x0, x1) in ((3.0, 1.0), (5.4, 4.6), (8.6, 9.4), (11.0, 13.0)): h.line([(x0, -1.6), (x1, 2.6)], 1)
            tail = h.Pg([(12.6, 10.0), (14.6, 10.6), (15.2, 13.6), (14.0, 16.6), (12.8, 14.0)]); h.ball(tail, 13.2, 11.6, 2.4, 4.6); tie = Shp(fig, h.hx, h.hy, 'trim'); tie.flat(tie.E(13.6, 10.4, 1.3, 0.8), 0.6); h.extra = tie
        elif s:
            m = noface((h.E(5.2, 4.6, 7.8, 6.8) & (h.R(-4, -4, 8, 10) | h.R(-4, -4, 12, 2)))); h.ball(m, 4.0, 0.0, 9.0, 8.8, amb=0.32); h.band(m, 5.0, 1.8, 8.0, 7.0, w=0.18, dl=0.32)
            tail = h.Pg([(1.6, 8.6), (-0.6, 9.2), (-2.4 - sw * 0.6, 12.4), (-2.6 - sw, 15.4), (-0.8 - sw, 16.0), (0.4 - sw * 0.5, 12.6), (2.0, 10.4)])
            h.ball(tail, -1.0, 11.0, 3.4, 5.0); h.line([(-0.6 - sw * 0.4, 11.0), (-1.6 - sw, 15.0)], 1)
            for (x0, y0, x1, y1) in ((10.0, 0.6, 2.0, 2.4), (8.0, 3.0, 1.0, 6.0)): h.line([(x0, y0), (x1, y1)], 1)
            tie = Shp(fig, h.hx, h.hy, 'trim'); tie.flat(tie.E(0.8, 9.6, 1.2, 1.0), 0.6); h.extra = tie
        else:
            crown = _crown(h, view); _lit(h, crown, view); tail = h.Pg([(5.4, 9.4), (8.6, 9.4), (8.8, 13.0), (7.0, 16.4), (5.2, 13.0)])
            h.ball(tail, 6.0, 11.0, 3.0, 5.0); h.line([(7.0, 11.0), (7.0, 15.4)], 1)
            for x in (4.0, 10.0): h.line([(x, -0.4), (7.0 + (x - 7.0) * 0.4, 8.6)], 1)
            tie = Shp(fig, h.hx, h.hy, 'trim'); tie.flat(tie.R(6, 9, 8, 10), 0.6); h.extra = tie
    elif style == 'tousled':                                          # 1.27.0: blown over to one side (it was the messy one again, with fewer points)
        d = -1 if b else 1; X_ = (lambda x: x) if d > 0 else (lambda x: 14.0 - x)
        crown = _crown(h, view, puff=0.4, temple=7.0); _lit(h, crown, view, ry=8.4)
        if f or b:
            for q in ([(3.0, 0.0), (8.0, -4.4), (17.4, -4.2), (13.0, -0.6)], [(6.0, 1.0), (13.0, -2.0), (18.6, -0.8), (14.4, 2.4)], [(9.0, 3.0), (14.0, 1.6), (18.2, 4.2), (14.2, 5.2)]): h.ball(h.Pg([(X_(x), y) for x, y in q]), X_(8.0), -2.0, 9.5, 7.0, amb=0.32)
            for q in ([(5.0, -1.4), (14.6, -2.6)], [(8.0, 1.2), (15.6, 0.4)]): h.line([(X_(x), y) for x, y in q], 1)
        if f: locks([((-0.6, 2.6), (3.0, 1.6), (4.0, 5.6)), ((2.4, 1.4), (6.4, 1.2), (7.8, 5.0)), ((5.8, 1.2), (10.4, 1.4), (11.6, 5.2)), ((9.8, 1.4), (14.4, 2.4), (15.2, 7.4))])
        elif s:
            for q in ([(3.0, 0.4), (-1.0, -3.6), (-5.2, -3.0), (-2.4, 0.6)], [(1.6, 3.0), (-3.0, 0.4), (-6.0, 2.2), (-2.6, 4.4)], [(2.0, 6.0), (-2.6, 4.6), (-4.8, 7.2), (-1.4, 8.0)]): h.ball(h.Pg(q), 2.0, -1.0, 9.0, 7.6, amb=0.32)
            h.line([(1.0, -1.4), (-3.6, -2.4)], 1); h.line([(0.4, 2.0), (-4.4, 2.0)], 1); locks([((5.5, 1.0), (9.0, 1.0), (10.6, 4.2)), ((8.4, 1.2), (12.8, 2.2), (14.0, 5.4))])


# ------------------------------------------------------------------ 0.92.11: twelve more hairstyles
NEW_HAIR = ['buzz', 'spiky', 'afro', 'locs', 'pigtails', 'topknot', 'shaggy', 'wavy', 'quiff', 'mullet', 'buns', 'receding']


def _rope(h, pts, w, sw_line=True):
    """A rope of hair through pts (a loc, a lock): a chain of round beads, each with its own light, a dark seam down its shaded side."""
    for i, (x, y) in enumerate(pts):
        m = h.E(x, y, w, w * 1.05)
        if i: px, py = pts[i - 1]; m |= h.E((x + px) / 2.0, (y + py) / 2.0, w * 0.85, w)
        h.ball(m, x - w * 0.6, y - w * 0.6, w * 1.6, w * 1.4, amb=0.26)
    if sw_line:
        for i in range(1, len(pts)): (x0, y0), (x1, y1) = pts[i - 1], pts[i]; h.line([(x0 + w * 0.7, y0), (x1 + w * 0.7, y1)], 1)


def _tie(fig, h, hx, hy, m):
    t = Shp(fig, hx, hy, 'trim'); t.flat(m, 0.6); h.extras = getattr(h, 'extras', []) + [t]


def _new_hair(fig, h, style, view, sw, hx, hy, low=False):
    f = view == 'f'; s = view == 's'; b = view == 'b'; fh = _face_hole(view)
    def noface(m): return m & ~h.E(*fh) if fh else m
    if style == 'buzz':                                               # cropped close: no bigger than the skull, a straight hairline, a fine stipple
        if f: m = h.E(7.0, 5.0, 7.1, 6.0) & (h.R(-1, -3, 15, 3) | (h.R(-1, -3, 15, 7) & ~h.R(1, -3, 13, 20)))
        elif s: m = (h.E(5.8, 5.0, 6.9, 6.2) & h.R(-2, -3, 8, 9)) | (h.E(5.8, 5.0, 6.9, 6.2) & h.R(-2, -3, 12, 2))
        else: m = h.E(7.0, 5.2, 7.1, 6.3) & h.R(-1, -3, 15, 9)
        h.ball(m, 5.0, 1.0, 9.0, 8.0, amb=0.22, k=0.75)
        h.dots = [(xx, yy, 1) for yy in range(-2, 9) for xx in range(-1, 16) if (xx + yy * 2) % 4 == 0]      # the cut tips catch the light
    elif style == 'spiky':                                            # big spikes standing up off the crown, a fringe of points over the brow
        crown = _crown(h, view, puff=0.4); _lit(h, crown, view)
        if f or b:
            spikes = [((-2.5, 4.5), (0.5, 0.5), (-5.4, -0.6)), ((-0.5, 1.0), (4.0, -1.0), (-2.2, -4.2)), ((3.0, -0.5), (7.5, -1.5), (4.2, -4.8)),
                      ((6.5, -1.5), (11.0, -0.5), (10.4, -4.8)), ((10.0, -1.0), (14.5, 1.0), (16.4, -4.0)), ((13.5, 0.5), (16.5, 4.5), (19.4, -0.4))]
        else:                                                         # (the tips kept below the frame's top as the head bobs)
            spikes = [((-3.0, 6.0), (0.0, 1.0), (-6.8, 1.0)), ((-1.0, 2.0), (3.0, -1.0), (-4.6, -3.4)), ((2.0, -0.5), (6.5, -1.5), (1.8, -4.8)),
                      ((5.5, -1.5), (10.0, -0.5), (8.8, -4.8)), ((9.0, -0.5), (13.0, 1.5), (14.4, -3.4))]
        for (a, c, tip) in spikes: h.ball(h.Pg([a, c, tip]), 6.0, -2.0, 9.0, 8.0)
        for (a, c, tip) in spikes[1:-1]: h.line([((a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0 + 0.6), ((a[0] + c[0] + tip[0] * 2) / 4.0, (a[1] + c[1] + tip[1] * 2) / 4.0)], 1)
        if f: locks = [((0.0, 2.0), (4.0, 2.0), (1.6, 6.4)), ((3.5, 2.0), (8.0, 2.0), (5.8, 5.6)), ((7.0, 2.0), (11.0, 2.0), (9.6, 6.0)), ((10.5, 2.0), (14.0, 2.5), (13.8, 6.8))]
        elif s: locks = [((6.0, 1.0), (10.5, 1.5), (9.4, 5.6)), ((9.5, 1.5), (13.5, 2.5), (14.6, 5.6))]
        else: locks = [((-1.0, 6.0), (3.0, 7.0), (0.5, 11.0)), ((3.0, 7.0), (7.0, 7.5), (5.0, 11.5)), ((7.0, 7.5), (11.0, 7.0), (9.0, 11.5)), ((11.0, 7.0), (15.0, 6.0), (13.5, 11.0))]
        for (a, c, tip) in locks: h.ball(h.Pg([a, c, tip]), 7.0, 3.0, 8.5, 6.5)
        for (a, c, tip) in locks[:-1]: h.line([tip, (tip[0] + 0.5, tip[1] - 3.0)], 1)
    elif style == 'afro':                                             # a big round crown of tight curls, wider than the head
        k = 0.8 if low else 1.0                                       # under a hat it is pressed in a little
        if f: m = noface(h.E(7.0, 4.4, 10.6 * k, 8.8) & h.R(-5, -8, 19, 11))      # its top kept below the frame's top as the head bobs
        elif s: m = noface(h.E(4.6 + (1.0 if low else 0.0), 4.4, 10.2 * k, 8.8) & h.R(-6, -8, 16, 12))
        else: m = h.E(7.0, 4.6, 10.6 * k, 9.0) & h.R(-5, -8, 19, 13)
        h.ball(m, 4.0, -2.0, 12.0, 11.0, amb=0.3); h.band(m, 5.0, -1.0, 11.0, 10.0, w=0.16, dl=0.22)
        h.dots = []                                                   # the texture: tight curls, a shadow under each and a light on top
        for yy in range(-7, 13, 2):
            for xx in range(-6, 21, 3):
                cx = xx + (1 if (yy // 2) % 2 else 0)
                h.dots += [(cx, yy, 1), (cx + 1, yy + 1, -1)]
    elif style == 'locs':                                             # locs: a neat crown, ropes falling to the shoulders
        crown = _crown(h, view, low_nape=8.0 if b else 10.0, puff=0.4); _lit(h, crown, view, ry=8.4)
        if f:
            h.ball(h.Pg([(0.5, 2.0), (7.0, 0.6), (13.5, 2.0), (13.0, 4.0), (7.0, 2.6), (1.0, 4.0)]), 7.0, 1.0, 8.0, 4.0)
            h.line([(4.0, 0.6), (3.4, 3.4)], 1); h.line([(10.0, 0.6), (10.6, 3.4)], 1)
            for x0, dx in ((-1.8, -0.3), (0.8, 0.0), (13.2, 0.0), (15.8, 0.3)): _rope(h, [(x0, 6.4), (x0 + dx, 9.0), (x0 + dx * 2, 11.6), (x0 + dx * 2, 14.2), (x0 + dx * 2, 16.4)], 1.0)
        elif s:
            for k, x0 in enumerate((-2.2, 0.6, 3.4)): _rope(h, [(x0, 6.4 + k * 0.4), (x0 - sw * 0.3, 9.2), (x0 - sw * 0.6, 12.0), (x0 - sw * 0.9, 14.8), (x0 - sw, 17.0 - k * 0.6)], 1.0)
            h.ball(h.Pg([(6.0, 0.8), (12.8, 2.2), (12.4, 4.0), (8.0, 2.6)]), 8.0, 1.0, 6.0, 4.0)
        else:
            for x0 in (-0.6, 2.4, 5.4, 8.6, 11.6, 14.6): _rope(h, [(x0, 6.4), (x0, 9.0), (x0, 11.6), (x0 + (0.3 if x0 > 7 else -0.3), 14.2), (x0 + (0.4 if x0 > 7 else -0.4), 16.6)], 1.0)
    elif style == 'pigtails':                                         # a middle parting and two plaits tied low, over the shoulders
        crown = _crown(h, view, low_nape=10.5); _lit(h, crown, view)
        if f:
            h.ball(h.Pg([(0.0, 2.0), (6.8, 1.0), (3.0, 4.0), (0.4, 6.2)]) | h.Pg([(7.2, 1.0), (14.0, 2.0), (13.6, 6.2), (11.0, 4.0)]), 7.0, 2.5, 8.5, 6.0)
            h.line([(7.0, -0.6), (7.0, 2.4)], 1)
            sides = [[(-0.6, 9.0), (-1.0, 11.4), (-0.8, 13.8), (-0.4, 16.0)], [(14.6, 9.0), (15.0, 11.4), (14.8, 13.8), (14.4, 16.0)]]
        elif s:
            h.ball(h.Pg([(6.0, 1.0), (12.8, 2.5), (12.2, 4.6)]), 8.0, 2.0, 6.0, 4.0)
            sides = [[(0.0 - sw * 0.2, 9.0), (-0.4 - sw * 0.5, 11.4), (-0.2 - sw * 0.8, 13.8), (0.2 - sw, 16.0)]]
        else:
            h.line([(7.0, -0.6), (7.0, 8.0)], 1)
            sides = [[(1.6, 9.0), (1.0, 11.4), (0.8, 13.8), (0.8, 16.0)], [(12.4, 9.0), (13.0, 11.4), (13.2, 13.8), (13.2, 16.0)]]
        for pts in sides:
            for i, (x, y) in enumerate(pts): h.ball(h.E(x, y, 1.6 - i * 0.12, 1.4), x - 0.5, y - 0.6, 2.0, 1.7); h.line([(x - 1.0, y + 0.4), (x + 0.9, y - 0.5)], 1)
            ex, ey = pts[-1]; _tie(fig, h, hx, hy, h.E(ex, ey + 1.5, 1.1, 0.7)); h.ball(h.E(ex, ey + 2.7, 0.9, 1.0), ex, ey + 2.2, 1.4, 1.4)
        if f:                                                         # the ties sit high on the shoulders, behind the plaits' tops: none at the head
            pass
    elif style == 'topknot':                                          # combed straight back from the brow and tied in a little knot on top
        if f: m = noface(h.E(7.0, 4.8, 8.0, 7.0) & h.R(-2, -5, 16, 7)) & ~(h.R(1, 3, 13, 9))
        elif s: m = noface(h.E(5.6, 4.8, 7.8, 7.0) & (h.R(-3, -5, 9, 10) | h.R(-3, -5, 14, 3)))
        else: m = h.E(7.0, 5.0, 8.0, 7.2) & h.R(-2, -5, 16, 10)
        _lit(h, m, view, cy=3.0)
        for x in ((3.0, 5.5, 8.5, 11.0) if not s else (2.0, 5.0, 8.0)):
            h.line([(x, -0.4), (x + (0.0 if not s else -2.0), 2.6 if f else 6.0)], 1)      # the comb lines, running back over the crown
        kx = 7.0 if not s else 3.6
        knot = h.E(kx, -2.6, 2.6, 2.1); h.ball(knot, kx - 1.0, -3.4, 3.0, 2.6); h.band(knot, kx - 0.8, -3.0, 2.8, 2.4)
        _tie(fig, h, hx, hy, h.R(kx - 1.6, -1, kx + 1.6, 0))
    elif style == 'shaggy':                                           # layered and choppy to the jaw, a ragged fringe over the brows
        crown = _crown(h, view, low_nape=12.5, puff=0.6, temple=11.0); _lit(h, crown, view, ry=8.6)
        if f:
            locks = [((-0.5, 2.0), (3.5, 1.5), (1.0, 6.4)), ((2.5, 1.5), (6.5, 1.0), (4.4, 5.8)), ((5.5, 1.0), (9.5, 1.0), (7.6, 6.0)), ((8.5, 1.0), (12.0, 1.5), (10.6, 5.6)), ((11.0, 1.5), (14.5, 2.0), (13.6, 6.6))]
            ends = [((-2.0, 6.0), (1.5, 6.0), (-1.2, 12.6)), ((-1.5, 8.0), (1.0, 8.0), (0.6, 13.4)), ((12.5, 6.0), (16.0, 6.0), (15.2, 12.6)), ((13.0, 8.0), (15.5, 8.0), (13.4, 13.4))]
        elif s:
            locks = [((5.5, 1.0), (9.5, 1.0), (8.0, 5.6)), ((8.5, 1.5), (13.0, 2.5), (12.8, 5.8))]
            ends = [((-3.0, 6.0), (1.0, 6.0), (-2.4, 12.8)), ((0.0, 7.0), (4.0, 7.0), (2.2, 13.6)), ((3.0, 7.0), (6.0, 7.0), (5.2, 12.6))]
        else:
            locks = []
            ends = [((-2.0, 6.0), (2.0, 6.0), (-1.0, 13.2)), ((1.5, 7.0), (5.5, 7.0), (3.4, 14.0)), ((5.0, 7.0), (9.0, 7.0), (7.0, 13.4)), ((8.5, 7.0), (12.5, 7.0), (10.6, 14.0)), ((12.0, 6.0), (16.0, 6.0), (15.0, 13.2))]
        for (a, c, tip) in ends: h.ball(h.Pg([a, c, tip]), 4.0, 6.0, 9.0, 9.0)
        for (a, c, tip) in locks: h.ball(h.Pg([a, c, tip]), 7.0, 3.0, 8.5, 6.5)
        for (a, c, tip) in locks[:-1] + ends[:-1]: h.line([tip, (tip[0] + 0.4, tip[1] - 3.0)], 1)
    elif style == 'wavy':                                             # soft waves to the shoulders, parted in the middle
        crown = _crown(h, view, low_nape=15.0, puff=0.5, temple=12.0); _lit(h, crown, view, ry=8.4)
        if f:
            h.ball(h.Pg([(0.0, 2.0), (6.8, 1.0), (3.0, 4.2), (0.6, 7.0)]) | h.Pg([(7.2, 1.0), (14.0, 2.0), (13.4, 7.0), (11.0, 4.2)]), 7.0, 2.5, 8.5, 6.0)
            h.line([(7.0, -0.4), (7.0, 2.4)], 1)
            for side in (-1, 1):
                x0 = -0.6 if side < 0 else 14.6
                for k, (dy, dx) in enumerate(((6.0, 0.0), (8.6, -0.8 * side), (11.2, 0.2 * side), (13.8, -0.8 * side), (15.6, 0.0))):
                    h.ball(h.E(x0 + dx, dy, 1.9, 1.7), x0 + dx - 0.6, dy - 0.7, 2.4, 2.2)
                h.line([(x0 + 0.3 * side, 7.0), (x0 - 0.4 * side, 15.0)], 1)
        elif s:
            back = h.Pg([(-1.5, 4.0), (5.0, 4.0), (5.5, 11.0), (4.0, 15.6), (-1.2 - sw, 16.0), (-2.2 - sw * 0.5, 10.0)])
            h.ball(back, 1.0, 7.0, 6.0, 10.0)
            for k, dy in enumerate((5.0, 7.6, 10.2, 12.8, 15.0)): h.ball(h.E(-1.6 - sw * k * 0.2 + (0.8 if k % 2 else 0.0), dy, 1.8, 1.7), -2.0 - sw * k * 0.2, dy - 0.7, 2.4, 2.2)
            h.ball(h.Pg([(6.0, 1.0), (12.8, 2.5), (12.2, 4.6)]), 8.0, 2.0, 6.0, 4.0); h.line([(1.4, 7.0), (0.8 - sw * 0.6, 15.0)], 1)
        else:
            m = h.R(-2, 5, 16, 16) & h.E(7.0, 8.0, 8.8, 8.6)
            h.ball(m, 6.0, 6.0, 9.0, 10.0)
            for k, x in enumerate((-0.4, 3.0, 7.0, 11.0, 14.4)): h.ball(h.E(x, 15.0 - (k % 2) * 0.8, 2.0, 1.5), x - 0.6, 14.4, 2.4, 2.0)
            for x in (3.0, 7.0, 11.0): h.line([(x - 0.4, 7.0), (x + 0.4, 10.0)], 1); h.line([(x + 0.4, 10.4), (x - 0.4, 14.0)], 1)
    elif style == 'quiff':                                            # short at the sides, the front brushed up and forward in a tall wave
        if f: base = noface(h.E(7.0, 5.0, 7.9, 7.0) & h.R(-2, -3, 16, 7))
        elif s: base = noface(h.E(5.6, 5.0, 7.6, 6.8) & (h.R(-3, -3, 9, 10) | h.R(-3, -3, 14, 3)))
        else: base = h.E(7.0, 5.0, 7.9, 7.0) & h.R(-2, -3, 16, 9)
        h.ball(base, 5.0, 2.0, 9.0, 8.0, amb=0.32)
        if f: wave = h.E(7.0, -1.4, 6.6, 3.8) & h.R(-1, -6, 15, 2) | h.E(7.6, 1.0, 5.8, 2.0)
        elif s: wave = h.Pg([(1.5, 1.0), (3.0, -3.0), (7.0, -5.2), (11.5, -5.0), (14.6, -3.0), (13.6, -0.6), (12.0, 1.6), (8.0, 1.0)])
        else: wave = h.E(7.0, -1.0, 6.2, 3.4) & h.R(-1, -6, 15, 2)
        h.ball(wave, 5.5, -4.0, 8.0, 5.0); h.band(wave, 6.0, -3.0, 7.0, 4.5, dl=0.32)
        if f: h.line([(4.0, -2.6), (5.6, 1.8)], 1); h.line([(9.0, -3.0), (9.4, 1.8)], 1)
        elif s: h.line([(5.0, -3.4), (8.0, 0.6)], 1); h.line([(9.6, -4.0), (11.6, 0.4)], 1)
    elif style == 'mullet':                                           # short in front, long at the back
        crown = _crown(h, view, low_nape=10.5); _lit(h, crown, view)
        if f:
            locks = [((0.5, 2.0), (4.5, 2.0), (2.0, 4.6)), ((3.5, 1.5), (8.0, 1.5), (5.2, 4.2)), ((7.0, 1.5), (11.5, 2.0), (9.8, 4.4)), ((10.5, 2.0), (14.0, 3.0), (13.4, 5.6))]
            for (a, c, tip) in locks: h.ball(h.Pg([a, c, tip]), 7.0, 3.0, 8.5, 6.5)
            for (a, c, tip) in locks[:-1]: h.line([tip, (tip[0] + 0.6, tip[1] - 3.2)], 1)
        elif s:
            h.ball(h.Pg([(6.0, 1.0), (10.0, 1.5), (8.0, 4.2)]) | h.Pg([(9.0, 1.5), (12.8, 2.5), (11.8, 4.6)]), 7.0, 3.0, 8.5, 6.5)
            back = h.Pg([(-1.5, 4.0), (4.0, 5.0), (4.6, 10.0), (3.4, 14.0), (1.4 - sw * 0.6, 15.6), (0.2 - sw, 14.4), (-1.2 - sw * 0.8, 15.2), (-1.8 - sw * 0.4, 10.0)])
            h.ball(back, 0.5, 7.0, 6.0, 10.0); h.line([(1.0, 8.0), (0.6 - sw * 0.6, 14.4)], 1)
        else:
            back = h.Pg([(-1.5, 6.0), (15.5, 6.0), (14.6, 11.0), (13.2, 15.4), (11.6, 14.4), (10.0, 16.0), (8.2, 14.6), (7.0, 16.2), (5.8, 14.6), (4.0, 16.0), (2.4, 14.4), (0.8, 15.4), (-0.6, 11.0)])
            h.ball(back, 6.0, 7.0, 9.0, 10.0)
            for x in (2.4, 5.8, 8.2, 11.6): h.line([(x, 9.0), (x, 14.0)], 1)
    elif style == 'buns':                                             # two round buns up on top, a blunt fringe under them
        crown = _crown(h, view, puff=0.2); _lit(h, crown, view)
        if f: h.ball(h.R(0, 1, 14, 4) & h.E(7.0, 4.0, 7.6, 5.5), 7.0, 2.0, 8.0, 5.0); h.line([(4.0, 2.0), (4.0, 3.6)], 2); h.line([(9.5, 2.0), (9.5, 3.6)], 1)
        elif s: h.ball(h.R(5, 1, 13, 4) & h.E(8.0, 4.0, 6.0, 5.5), 7.0, 2.0, 8.0, 5.0)
        spots = [(0.6, -1.2), (13.4, -1.2)] if (f or b) else [(3.6, -2.0)]
        for (bx, by) in spots:
            bun = h.E(bx, by, 2.9, 2.7); h.ball(bun, bx - 1.0, by - 1.2, 3.2, 3.0); h.band(bun, bx - 0.8, by - 0.8, 3.0, 2.8)
            h.line([(bx - 1.4, by + 0.6), (bx + 0.6, by - 1.6)], 1)
            _tie(fig, h, hx, hy, h.E(bx + (0.9 if bx < 7 else -0.9) * (1 if (f or b) else 0) + (1.2 if s else 0.0), by + 2.1, 1.3, 0.6))
    elif style == 'receding':                                         # thin on top: hair round the sides and back only, the crown bare
        if f: m = (h.R(-2, 3, 2, 9) | h.R(12, 3, 16, 9)) & h.E(7.0, 6.0, 8.0, 6.6)
        elif s: m = (h.R(-3, 3, 7, 10) & h.E(5.0, 6.0, 7.6, 6.2)) & ~h.E(10.0, 8.8, 4.6, 5.4)
        else: m = h.R(-2, 4, 16, 10) & h.E(7.0, 6.0, 8.0, 6.4)
        h.ball(m, 4.0, 4.0, 9.0, 7.0, amb=0.32)
        if b: h.line([(4.0, 5.0), (4.4, 9.0)], 1); h.line([(10.0, 5.0), (9.6, 9.0)], 1)
        h.shine = [(4, 1), (5, 1), (3, 2), (4, 2)] if not s else [(5, 1), (6, 1), (4, 2)]


# styles the game offers (data/humans.json "hairs"), and the names kept for compatibility with the old HAIR table
HAIR = {k: {} for k in ['short', 'messy', 'pony', 'long', 'bob', 'bun', 'braid', 'curly', 'crest', 'swept', 'twin'] + NEW_HAIR}


def hair_over(fig, style, view, b, low=False):
    return draw_hair(fig, style, view, b.hx, b.hy, b.p.get('swing', 0) if view == 's' else 0, low)


def hair_under(fig, style, b):
    if style in ('long', 'pony', 'wavy', 'locs', 'mullet'): draw_hair(fig, style, 'f', b.hx, b.hy, 0, False, part='under')


# ------------------------------------------------------------------ beards
def beard(fig, view, style, b):
    if view == 'b' or style in (None, 'none'): return
    h = Shp(fig, b.hx, b.hy, 'hair'); f = view == 'f'
    if style in ('short', 'full'):
        if f:
            jaw = (h.E(7.0, 8.6, 7.2, 4.6) & h.R(-1, 8, 15, 14)) & ~h.E(7.0, 9.3, 4.6, 2.2)
            if style == 'full': jaw |= h.Pg([(1.0, 10.0), (13.0, 10.0), (12.0, 14.5), (9.0, 17.0), (5.0, 17.0), (2.0, 14.5)]) & ~h.E(7.0, 10.0, 2.6, 1.2)
            h.ball(jaw, 6.0, 9.0, 8.0, 7.0); h.band(jaw, 6.0, 10.0, 7.0, 6.0, dl=0.2)
            if style == 'full': h.line([(5.0, 12.5), (5.6, 16.0)], 1); h.line([(9.0, 12.5), (8.4, 16.0)], 1)
        else:
            jaw = (h.E(8.0, 8.8, 6.0, 4.4) & h.R(2, 8, 15, 14)) & ~h.E(11.5, 9.6, 2.0, 1.6)
            if style == 'full': jaw |= h.Pg([(5.0, 10.0), (12.5, 10.0), (12.0, 14.0), (9.0, 16.5), (6.5, 14.0)])
            h.ball(jaw, 7.0, 9.0, 7.0, 7.0)
    if style == 'long':                                               # 0.92.11: a long beard, down over the chest to a point
        if f: jaw = (h.Pg([(0.0, 8.0), (14.0, 8.0), (13.4, 13.0), (11.0, 17.0), (7.0, 20.4), (3.0, 17.0), (0.6, 13.0)]) & ~h.E(7.0, 8.4, 5.0, 2.4)) & ~h.E(7.0, 10.6, 1.6, 0.7)
        else: jaw = h.Pg([(4.0, 8.0), (13.0, 9.4), (13.4, 12.6), (12.0, 16.4), (10.0, 19.6), (8.4, 15.6), (5.4, 12.0)]) & ~h.E(11.6, 9.4, 2.0, 1.4)
        h.ball(jaw, 6.0 if f else 8.0, 10.0, 8.0, 9.0); h.band(jaw, 6.0 if f else 8.0, 11.0, 7.0, 8.0, dl=0.2)
        if f: h.line([(4.6, 12.0), (5.8, 17.4)], 1); h.line([(9.4, 12.0), (8.2, 17.4)], 1); h.line([(7.0, 13.0), (7.0, 19.0)], 2)
        else: h.line([(9.0, 12.0), (10.2, 18.4)], 1)
    if style == 'goatee':                                             # a tuft on the chin
        tuft = h.Pg([(5.0, 11.6), (9.0, 11.6), (8.6, 14.4), (7.0, 15.6), (5.4, 14.4)]) if f else h.Pg([(10.4, 11.6), (13.4, 11.4), (13.0, 14.2), (11.4, 15.0)])
        h.ball(tuft, 6.0 if f else 11.0, 12.0, 3.0, 3.0)
    if style == 'chops':                                              # mutton chops: thick whiskers down each cheek, joined by the moustache
        if f: ch = (h.R(-1, 5, 3, 12) & h.E(1.0, 9.0, 2.6, 4.6)) | (h.R(11, 5, 15, 12) & h.E(13.0, 9.0, 2.6, 4.6))
        else: ch = h.R(6, 8, 10, 13) & h.E(7.8, 10.2, 2.0, 3.0)
        h.ball(ch, 2.0 if f else 6.0, 7.0, 4.0, 5.0)
        if f: h.line([(0.6, 7.0), (1.0, 11.0)], 1); h.line([(13.4, 7.0), (13.0, 11.0)], 1)
    if style in ('short', 'full', 'goatee', 'chops', 'long'):        # the moustache
        mo = h.Pg([(3.6, 10.1), (10.4, 10.1), (9.6, 11.0), (7.0, 10.6), (4.4, 11.0)]) if f else h.Pg([(9.0, 9.8), (13.0, 9.8), (12.4, 10.9), (9.6, 10.9)])
        h.ball(mo, 6.0, 9.6, 5.0, 2.0)
    m = h.lay(contour_onto=(fig.m != '') & (fig.m != 'hair') & (fig.m != 'skin') & (fig.m != 'eye') & (fig.m != 'ink') & (fig.m != 'petal_white'))
    if style == 'moustache':                                          # a handlebar: thick under the nose, the ends waxed up into curls
        px = ([(4, 10, 3), (5, 10, 3), (6, 10, 2), (7, 10, 2), (8, 10, 2), (9, 10, 1), (3, 11, 2), (4, 11, 1), (9, 11, 1), (10, 11, 1), (2, 10, 3), (11, 10, 2), (1, 9, 3), (12, 9, 2)] if f
              else [(9, 10, 3), (10, 10, 2), (11, 10, 2), (12, 10, 2), (13, 10, 1), (9, 11, 1), (8, 10, 2), (7, 9, 3)])
        for (x, y, tt) in px: fig.put(b.hx + x, b.hy + y, 'hair', tt)
        return
    if style == 'stubble':                                            # stubble: a sparse stipple of the hair's dark along the jaw, the lip and the chin
        for y in range(10, 14):
            for x in (range(1, 14) if f else range(7, 14)):
                if (x + y) % 2 == 0 and fig.m[b.hy + y, b.hx + x] == 'skin' and (y >= 11 or (f and x in (5, 8)) or (not f and x in (11, 13))) and not (f and y == 11 and x in (6, 7)):
                    fig.put(b.hx + x, b.hy + y, 'hair', 1)
        return
    if style in ('goatee', 'chops'): return                            # the mouth shows under these as it is
    if f: fig.put(b.hx + 6, b.hy + 11, 'hair', 0); fig.put(b.hx + 7, b.hy + 11, 'hair', 0)      # the mouth stays: a dark line in the beard
    else: fig.put(b.hx + 12, b.hy + 11, 'hair', 0)


# ------------------------------------------------------------------ 0.92.11: eyewear (fixed colours: no key ramp, so the look's swaps leave it be)
EYEWEAR = ['glasses', 'specs', 'shades', 'patch', 'monocle']


def eyewear(fig, view, hx, hy, style):
    """Round wire glasses, square dark specs, shades, an eyepatch: drawn over the face, under the hair. 1.1.2: fitted to the wider eyes."""
    if style in (None, 'none'): return
    ey = EY; f = view == 'f'; s = view == 's'; bk = view == 'b'
    def P(x, y, mat, tt):
        fig.put(hx + x, hy + y, mat, tt, 13)
    if style == 'monocle':                                              # 1.27.0: a round glass over the eye on our right, on a fine chain
        if view == 'f': q = [(9, 5), (10, 5), (11, 5), (8, 6), (8, 7), (8, 8), (12, 6), (12, 7), (12, 8), (9, 9), (10, 9), (11, 9)]; ch = [(13, 9), (13, 10), (12, 11)]
        elif view == 's': q = [(9, 5), (10, 5), (11, 5), (8, 6), (8, 7), (8, 8), (12, 6), (12, 7), (9, 9), (10, 9), (11, 9)]; ch = [(8, 10), (7, 11)]
        else: return
        for i, (x, y) in enumerate(q): fig.put(hx + x, hy + y, 'gold', 4 if y <= 6 else 3 if y <= 8 else 2, 11)
        for (x, y) in ch: fig.put(hx + x, hy + y, 'gold', 2, 11)
        return
    if style == 'patch':                                              # a leather patch over the left eye, its strap round the head
        if f:
            for y in range(ey - 1, ey + 3):
                for x in range(8, 13): P(x, y, 'cloth_black', 2 if y < ey + 1 else 1)
            for x in (9, 10, 11): P(x, ey + 3, 'cloth_black', 1)
            P(9, ey - 1, 'cloth_black', 3)
            for (x, y) in ((13, ey - 2), (7, ey - 1), (6, ey - 2), (5, ey - 2), (4, ey - 3), (3, ey - 3), (2, ey - 3), (1, ey - 3), (0, ey - 2)): P(x, y, 'cloth_black', 1)
        elif s:
            for y in range(ey - 1, ey + 3):
                for x in range(8, 12): P(x, y, 'cloth_black', 2 if y < ey + 1 else 1)
            for (x, y) in ((7, ey - 1), (6, ey - 2), (5, ey - 2), (4, ey - 2), (3, ey - 2), (2, ey - 2), (1, ey - 2), (0, ey - 2)): P(x, y, 'cloth_black', 1)
        else:
            for x in range(0, 14): P(x, ey - 2 if 2 <= x <= 11 else ey - 1, 'cloth_black', 1)
        return
    if bk: return                                                     # glasses do not show from behind
    if style == 'glasses': frame, ft, lens = 'brass', 2, None
    elif style == 'specs': frame, ft, lens = 'wood_dark', 1, None
    else: frame, ft, lens = 'cloth_black', 1, ('cloth_black', 2)
    for (x0, w) in ([(2, 3), (9, 3)] if f else [(9, 2)]):
        y = ey
        for dx in range(w): P(x0 + dx, y - 1, frame, ft); P(x0 + dx, y + 3, frame, ft)      # over and under
        for dy in range(3): P(x0 - 1, y + dy, frame, ft); P(x0 + w, y + dy, frame, ft)       # the sides
        if style != 'glasses':                                        # square: the corners too
            for (dx, dy) in ((-1, -1), (w, -1), (-1, 3), (w, 3)): P(x0 + dx, y + dy, frame, ft)
        if lens:                                                      # shades: dark lenses with a glint
            for dx in range(w):
                for dy in range(3): P(x0 + dx, y + dy, lens[0], lens[1])
            P(x0, y, 'cloth_gray', 4)
    if f:
        for x in (6, 7): P(x, ey, frame, ft)                            # the bridge
    else:
        for x in (5, 6, 7): P(x, ey, frame, ft)                         # the arm back to the ear


# ------------------------------------------------------------------ hats
HATS_ALL = ['cap', 'straw', 'bandana', 'hood', 'wizard', 'beanie', 'beret', 'headscarf']
HAT_COVERS = {'cap': 4, 'straw': 4, 'bandana': 0, 'hood': 13, 'wizard': 4, 'beanie': 5, 'beret': 3, 'headscarf': 13}


def hat(fig, name, view, b, o):
    h = Shp(fig, b.hx, b.hy, 'hat'); f = view == 'f'; s = view == 's'; bk = view == 'b'; trim = Shp(fig, b.hx, b.hy, 'trim'); trim_used = False
    if name == 'cap':
        crown = h.E(7.0 if not s else 6.0, 2.6, 7.8, 5.4) & h.R(-2, -5, 16, 4)
        h.ball(crown, 5.0, -0.5, 8.0, 6.0); h.band(crown, 5.0, -0.5, 8.0, 6.0)
        if f: vis = h.E(7.0, 4.3, 8.4, 1.8) & h.R(-2, 4, 16, 7); h.ball(vis, 6.0, 3.0, 9.0, 3.0, amb=0.2, k=0.9)
        elif s: vis = h.Pg([(8.0, 3.2), (16.0, 3.6), (16.0, 5.0), (8.0, 4.6)]); h.ball(vis, 12.0, 3.0, 6.0, 2.0)
        else: trim.flat(trim.R(5, 3, 9, 4), 0.6); trim_used = True
        trim.flat(trim.E(7.0 if not s else 6.0, -2.6, 1.2, 0.8), 0.6); trim_used = True
    elif name == 'straw':
        brim = h.E(7.0 if not s else 6.5, 3.4, 11.0, 2.6 if not s else 1.8); crown = h.E(7.0 if not s else 6.0, 0.6, 6.2, 4.2) & h.R(-3, -6, 17, 3)
        h.ball(brim, 4.0, 2.0, 12.0, 4.0, amb=0.35); h.ball(crown, 5.0, -2.0, 7.0, 5.0, amb=0.35); h.band(crown, 5.0, -2.0, 7.0, 5.0)
        for x in (-2.0, 2.0, 6.0, 10.0, 14.0): h.line([(x, 3.4), (x + 1.0, 4.6)], 2)          # the weave of the brim
        trim.flat(trim.R(1, 1, 13, 3) & crown, 0.6); trim_used = True
    elif name == 'bandana':
        bd = h.E(7.0 if not s else 6.0, 3.0, 7.6, 2.6) & h.R(-2, 1, 16, 6)
        h.ball(bd, 5.0, 2.0, 8.0, 3.0)
        if s or bk:                                                   # the knot and its tails
            k = h.E(-0.6, 3.4, 1.6, 1.4) | h.Pg([(-1.0, 3.6), (-3.6, 7.0), (-2.6, 7.6), (-0.4, 4.6)]) if s else h.E(7.0, 3.8, 1.6, 1.4) | h.Pg([(6.6, 4.4), (5.0, 8.4), (6.2, 8.6), (7.4, 5.0)]) | h.Pg([(7.4, 4.4), (9.4, 8.0), (8.4, 8.6), (7.0, 5.0)])
            h.ball(k, 6.0 if bk else -1.0, 3.0, 3.0, 3.0)
    elif name == 'hood':
        # 1.17.0: closer to the head, narrowing to the neck and falling in a point behind. It was a ball wider than the shoulders with a square corner at the back
        if f: hood = (h.E(7.0, 5.9, 8.3, 8.4) | h.Pg([(-0.9, 9.0), (14.9, 9.0), (13.4, 15.6), (0.6, 15.6)])) & ~h.E(7.0, 8.7, 5.7, 6.2)
        elif s: hood = (h.E(5.0, 5.7, 8.0, 7.8) | h.Pg([(-4.4, 6.6), (-1.6, 1.2), (3.0, 9.0)]) | h.Pg([(-2.6, 7.0), (7.0, 10.0), (5.6, 15.4), (0.4, 14.6), (-1.6, 11.6)])) & ~h.E(10.7, 8.5, 4.8, 5.9)
        else: hood = h.E(7.0, 5.9, 8.3, 8.4) | h.Pg([(-0.4, 9.0), (14.4, 9.0), (10.6, 14.4), (7.0, 17.0), (3.4, 14.4)])
        h.ball(hood, 4.5, 1.5, 10.0, 11.0); h.band(hood, 4.5, 1.5, 10.0, 10.0, dl=0.2)
        if f: h.line([(1.4, 6.0), (2.2, 12.0)], 1); h.line([(12.6, 6.0), (11.8, 12.0)], 1)
        if bk: h.line([(7.0, 0.0), (7.0, 12.0)], 1)
    elif name == 'wizard':
        brim = h.E(7.0 if not s else 6.5, 3.2, 10.4, 2.3 if not s else 1.7); h.ball(brim, 4.0, 2.0, 11.0, 3.0, amb=0.35)
        cone = h.Pg([(1.5, 2.5), (12.5, 2.5), (10.0, -1.5), (7.5, -3.6), (4.5, -4.4), (0.5, -3.6), (3.5, -1.5)]) if not s else h.Pg([(1.5, 2.5), (11.5, 2.5), (9.0, -1.5), (4.5, -3.8), (-1.0, -4.4), (3.0, -1.5)])
        h.ball(cone, 4.0, -3.0, 7.0, 7.0); h.band(cone, 4.0, -2.0, 6.0, 5.0)
        trim.flat(trim.R(2, 1, 13, 2) & h.Pg([(1.5, 2.6), (12.5, 2.6), (11.0, 0.0), (3.0, 0.0)]), 0.6); trim_used = True
        trim.flat(trim.E(1.0 if not s else -0.6, -3.6, 0.9, 0.9), 0.75)
    elif name == 'beanie':
        cap = h.E(7.0 if not s else 6.0, 2.2, 7.9, 6.0) & h.R(-2, -5, 16, 4)
        h.ball(cap, 5.0, -1.0, 8.0, 6.5); h.band(cap, 5.0, -1.0, 8.0, 6.5)
        fold = h.E(7.0 if not s else 6.0, 4.0, 8.2, 1.6) & h.R(-2, 3, 16, 6); h.ball(fold, 5.0, 3.0, 9.0, 3.0, amb=0.2, k=0.85)
        for x in (1, 4, 7, 10, 13) if not s else (0, 3, 6, 9): h.line([(x, 0.0), (x, 3.0)], 2)      # the knit ribs
        trim.flat(trim.E(7.0 if not s else 5.0, -3.8, 1.6, 1.3), 0.6); trim_used = True        # the pompom
    elif name == 'beret':
        br = h.E(8.0 if not s else 6.0, 0.8, 7.4, 2.6) if not s else h.Pg([(-1.0, 2.0), (2.0, -1.4), (9.0, -1.8), (13.5, 0.6), (11.0, 2.6)])
        h.ball(br, 6.0, -1.0, 8.0, 3.5); trim.flat(trim.E(8.0 if not s else 6.0, -1.6, 0.8, 0.8), 0.6); trim_used = True
    elif name == 'headscarf':                                          # a kerchief knotted at the nape: its hem across the brow, a print of dots, its point and tails behind
        if f: sc = (h.E(7.0, 3.0, 8.2, 6.0) & h.R(-2, -5, 16, 4)) | ((h.E(7.0, 4.0, 8.3, 4.2) & h.R(-2, 3, 16, 8)) & ~h.R(2, 3, 12, 8))
        elif s: sc = (h.E(5.4, 3.2, 8.0, 6.2) & h.R(-3, -5, 15, 4)) | (h.E(3.0, 4.0, 6.0, 4.4) & h.R(-3, 3, 7, 8)) | h.E(-1.4, 5.6, 1.5, 1.3) | h.Pg([(-1.6, 6.2), (-3.6, 10.0), (-2.4, 10.4), (-0.6, 6.6)])
        else: sc = (h.E(7.0, 3.6, 8.4, 6.8) & h.R(-2, -5, 16, 7)) | h.Pg([(3.4, 6.0), (10.6, 6.0), (7.0, 11.0)])
        h.ball(sc, 4.5, 0.5, 9.5, 8.0); h.band(sc, 4.5, 0.5, 9.5, 8.0, dl=0.2)
        for (x, y) in ((2.5, 0.5), (7.5, -2.5), (11.5, 0.5), (5.0, 2.5), (9.5, 2.5)) if f else (((1.5, 0.5), (6.0, -2.5), (8.0, 1.5), (3.5, 2.5)) if s else ((2.5, 0.5), (7.5, -2.5), (11.5, 0.5), (5.0, 3.5), (9.5, 3.5), (7.0, 7.5))):
            trim.flat(trim.E(x, y, 0.6, 0.6) & sc, 0.72)                 # the print: dots of the trim colour
        trim_used = True
    # 1.24.0: five more, for the people who play for the travel tools
    elif name == 'veil':                                               # the beekeeper's: a straw brim, the net turned up over it and hanging behind
        brim = h.E(7.0 if not s else 6.5, 3.4, 10.4, 2.4 if not s else 1.8); crown = h.E(7.0 if not s else 6.0, 0.8, 5.8, 4.0) & h.R(-3, -6, 17, 3)
        net = Shp(fig, b.hx, b.hy, 'cloth_gray')
        if f: nm = h.Pg([(-2.4, 3.6), (0.2, 4.4), (0.0, 13.0), (-2.2, 13.4)]) | h.Pg([(16.4, 3.6), (13.8, 4.4), (14.0, 13.0), (16.2, 13.4)])
        elif s: nm = h.Pg([(-3.6, 3.6), (3.4, 4.4), (1.6, 13.6), (-3.4, 13.4)])
        else: nm = h.Pg([(-2.4, 3.6), (16.4, 3.6), (15.8, 13.6), (-1.8, 13.6)])
        net.ball(nm, 5.0, 4.0, 11.0, 12.0, amb=0.45); net.dots = [(x, y, -1) for x in range(-4, 18) for y in range(3, 15) if (x + y) % 3 == 0]; net.lay()
        h.ball(brim, 4.0, 2.0, 12.0, 4.0, amb=0.35); h.ball(crown, 5.0, -2.0, 7.0, 5.0, amb=0.35); h.band(crown, 5.0, -2.0, 7.0, 5.0)
        for x in (-2.0, 2.0, 6.0, 10.0, 14.0): h.line([(x, 3.4), (x + 1.0, 4.6)], 2)
        trim.flat(trim.R(1, 1, 13, 3) & crown, 0.6); trim_used = True
    elif name == 'captain':                                            # a ferry captain's: a white top, a dark band with a gold badge, a black peak
        top = h.E(7.0 if not s else 6.0, 0.6, 8.6, 3.8) & h.R(-3, -5, 17, 2); h.ball(top, 5.0, -2.0, 9.0, 4.6, amb=0.5); bd = Shp(fig, b.hx, b.hy, 'cloth_navy')
        band_m = (h.E(7.0 if not s else 6.0, 2.6, 7.9, 2.6) & h.R(-2, 1, 16, 5)); bd.ball(band_m, 5.0, 1.0, 9.0, 3.0, amb=0.3); vis = Shp(fig, b.hx, b.hy, 'cloth_black')
        if f: vis.ball(h.E(7.0, 4.9, 7.4, 1.5) & h.R(-2, 4, 16, 7), 5.0, 3.6, 9.0, 3.0, amb=0.3)
        elif s: vis.ball(h.Pg([(8.0, 3.6), (15.4, 4.4), (15.0, 5.8), (8.0, 5.2)]), 12.0, 3.6, 6.0, 2.0, amb=0.3)
        m0 = h.lay(contour_onto=(fig.m != '') & (fig.m != 'hat')); bd.lay(contour_onto=(fig.m != '') & (fig.m != 'cloth_navy') & (fig.m != 'skin') & (fig.m != 'hat')); vis.lay()
        if not bk: gx = 7.0 if f else 12.0; trim.flat(trim.E(gx, 2.4, 1.6, 1.5), 0.75); trim.lay()
        return m0
    elif name == 'souwester':                                          # an oilskin hat: short in front, long down the back of the neck
        crown = h.E(7.0 if not s else 6.0, 1.6, 7.4, 5.2) & h.R(-3, -5, 17, 4)
        if f: brim = h.E(7.0, 4.0, 10.6, 2.2)
        elif s: brim = h.Pg([(-5.0, 7.4), (-2.0, 2.6), (12.0, 2.6), (15.6, 4.4), (12.0, 5.0), (2.0, 4.6), (-3.4, 8.8)])
        else: brim = h.Pg([(-3.4, 3.4), (17.4, 3.4), (15.4, 8.2), (7.0, 10.0), (-1.4, 8.2)])
        h.ball(brim, 4.0, 2.6, 12.0, 5.0, amb=0.35); h.ball(crown, 5.0, -1.6, 8.0, 6.0, amb=0.32); h.band(crown, 5.0, -1.4, 8.0, 6.0)
        h.line([(7.0, -3.0), (7.0, 3.0)] if not s else [(4.0, -3.0), (5.0, 3.0)], 2)
    elif name == 'wrap':                                               # a desert wrap: cloth wound round the head, its end hanging over a shoulder
        wr = h.E(7.0 if not s else 6.0, 1.6, 8.4, 5.6) & h.R(-3, -5, 17, 5); h.ball(wr, 4.5, -1.6, 9.0, 6.6, amb=0.34); h.band(wr, 4.5, -1.4, 9.0, 6.4, dl=0.2)
        for q in (((-1.0, 3.6), (9.0, -3.4)), ((3.0, 4.0), (14.0, -1.0)), ((-1.0, 0.4), (4.0, -3.6))): h.line(list(q), 1)
        tail = h.Pg([(12.4, 3.4), (15.4, 3.6), (15.8, 13.0), (13.2, 13.6)]) if f else (h.Pg([(-1.6, 3.4), (2.0, 4.0), (0.6, 13.6), (-2.6, 13.0)]) if s else h.Pg([(5.0, 4.0), (9.4, 4.0), (10.0, 13.6), (6.0, 14.0)]))
        h.ball(tail, 5.0, 5.0, 10.0, 11.0, amb=0.34)
    elif name == 'tophat':                                             # a gravedigger's best hat: tall, a little crushed, a ribbon round it
        brim = h.E(7.0 if not s else 6.0, 2.8, 9.4, 1.9 if not s else 1.5); tube = h.Pg([(1.4, 2.8), (0.8, -3.0), (5.0, -3.6), (12.4, -3.1), (12.2, 2.8)]) if not s else h.Pg([(0.8, 2.8), (0.4, -3.2), (5.0, -3.6), (11.2, -3.0), (11.0, 2.8)])
        h.ball(brim, 4.0, 1.6, 11.0, 3.0, amb=0.35); h.ball(tube, 3.4, -3.0, 9.0, 8.0, amb=0.3); trim.flat(trim.R(0, 0, 13, 2) & tube, 0.55); trim_used = True
    # 1.25.0: five more, for the shopkeepers, the tavern's regulars and the masters of the Ring
    elif name == 'toque':                                              # a baker's: a band and a soft, puffed crown
        x = 7.0 if not s else 6.0; puff = h.E(x - 4.0, -1.0, 3.8, 3.0) | h.E(x + 4.0, -1.0, 3.8, 3.0) | h.E(x, -1.6, 4.4, 3.2); bd = h.R(-1, 1, 15, 4) & h.E(x, 3.0, 7.4, 3.0)
        h.ball(puff, x - 3.0, -3.0, 8.0, 5.0, amb=0.5); h.ball(bd, x - 3.0, 1.0, 9.0, 4.0, amb=0.42); h.line([(x - 2.0, -3.0), (x - 1.6, 0.6)], 2); h.line([(x + 2.4, -3.0), (x + 2.0, 0.6)], 2)
    elif name == 'drover':                                             # a wide felt hat, its brim turned up at the sides, a feather for those who have one
        x = 7.0 if not s else 6.0; brim = (h.E(x, 3.2, 10.8, 1.9) | (h.Pg([(-4.4, 0.8), (-1.6, 3.0), (-1.0, 4.4), (-4.0, 3.0)]) | h.Pg([(18.4, 0.8), (15.6, 3.0), (15.0, 4.4), (18.0, 3.0)]))) if not s else h.E(x + .6, 3.2, 10.0, 1.7)
        crown = h.Pg([(x - 5.6, 3.0), (x - 5.0, -2.8), (x - 2.0, -4.0), (x, -3.0), (x + 2.0, -4.0), (x + 5.0, -2.8), (x + 5.6, 3.0)]); h.ball(brim, 4.0, 2.0, 12.0, 3.4, amb=0.36); h.ball(crown, x - 2.4, -2.6, 7.4, 6.0, amb=0.34); trim.flat(trim.R(-1, 1, 15, 2) & crown, 0.62); trim_used = True
    elif name == 'mushroom':                                           # a great soft hat like the cap of a mushroom: pale spots, gills under it
        x = 7.0 if not s else 6.0; g = Shp(fig, b.hx, b.hy, 'fur_cream'); g.flat(g.E(x, 3.6, 8.4, 1.5) & g.R(-4, 3, 18, 6), 0.45); g.lay()
        cap_ = h.E(x, 3.0, 10.6, 7.0) & h.R(-5, -5, 19, 3); h.ball(cap_, x - 3.4, -1.6, 11.0, 7.4, amb=0.34); m0 = h.lay(contour_onto=(fig.m != '') & (fig.m != 'hat') & (fig.m != 'skin')); sp = Shp(fig, b.hx, b.hy, 'fur_cream')
        for (cx, cy, r) in ((x - 5.6, 0.6, 1.4), (x - 0.4, -2.0, 1.6), (x + 4.6, 0.2, 1.5), (x + 8.0, 1.8, 0.8), (x - 8.2, 1.8, 0.8)): sp.flat(sp.E(cx, cy, r, r * .8) & cap_, 0.75)
        sp.lay(); return m0
    elif name == 'habit':                                              # a veil over a white band, down onto the shoulders
        x = 7.0 if not s else 5.4
        if f: v = (h.E(7.0, 5.6, 8.2, 8.4) | h.Pg([(-1.2, 7.0), (15.2, 7.0), (16.2, 17.4), (12.6, 17.4), (12.4, 10.0), (1.6, 10.0), (1.4, 17.4), (-2.2, 17.4)])) & ~h.E(7.0, 9.4, 5.8, 6.6)
        elif s: v = (h.E(5.0, 5.4, 7.9, 8.0) | h.Pg([(-2.8, 5.0), (5.6, 7.0), (4.6, 17.0), (-3.6, 17.4)])) & ~h.E(11.0, 9.4, 5.2, 6.6)
        else: v = h.E(7.0, 5.6, 8.2, 8.4) | h.Pg([(-1.2, 7.0), (15.2, 7.0), (15.8, 17.6), (-1.8, 17.6)])
        h.ball(v, 4.2, 1.0, 10.0, 13.0, amb=0.36); h.band(v, 4.2, 1.0, 10.0, 11.0, dl=0.18)
        if bk: h.line([(3.6, 8.0), (3.0, 16.0)], 2); h.line([(10.4, 8.0), (11.0, 16.0)], 1)
        if not bk: trim.flat((trim.R(1, 3, 13, 5) if f else trim.R(7, 3, 14, 5)) & ~(trim.E(7.0 if f else 11.0, 10.6, 6.6, 6.4)), 0.8); trim_used = True
    elif name == 'circlet':                                            # a ring of metal round the brow, leaves of it standing up, a stone in front
        x = 7.0 if not s else 6.0; ring = h.E(x, 3.0, 8.0, 1.5) & h.R(-2, 2, 16, 5) & ~h.E(x, 1.4, 6.6, 1.3); lv = np.zeros_like(ring)
        for q in ((1, 4, 7, 10, 13) if not s else (2, 5, 8, 11)): lv = lv | h.R(q, 0 if q != 7 or s else -1, q + 1, 3)
        h.ball(ring | lv, 4.0, 1.0, 10.0, 4.0, amb=0.55); m0 = h.lay()
        if not bk: gx = b.hx + (6 if f else 12); fig.put(gx, b.hy + 3, 'crystal_blue', 3, 13); fig.put(gx + 1, b.hy + 3, 'crystal_blue', 2, 13)
        return m0
    m = h.lay(contour_onto=(fig.m != '') & (fig.m != 'hat') & (fig.m != 'trim') & ~((fig.m == 'skin') & (np.arange(fig.h)[:, None] < b.hy + 3)))
    if trim_used: trim.lay()
    if name in ('cap', 'straw', 'wizard', 'veil', 'souwester', 'tophat', 'drover') and view != 'b':           # a brim throws a little shade on the face under it: the first skin there is below the hat
        for x in range(b.hx, b.hx + HW):
            for y in range(b.hy + 3, min(fig.h, b.hy + 9)):
                if fig.m[y, x] == 'skin' and fig.m[y - 1, x] in ('hat', 'cloth_gray'): fig.t[y, x] = max(1, fig.t[y, x] - 1); break
    return m


def marks(fig, view, b, o):
    """1.25.0: what tells somebody with a name from everybody else, a few pixels each: a white lock, half a mask of gold, a feather, a needle through the bun."""
    f = view == 'f'; s = view == 's'; hx, hy = b.hx, b.hy
    if o.get('streak'):
        for (x, y) in (((4, -1), (4, 0), (3, 1), (3, 2), (2, 3), (1, 4), (1, 5), (1, 6), (0, 7), (0, 8), (0, 9), (0, 10)) if f else (((8, -1), (9, 0), (10, 1), (10, 2), (9, 3), (8, 4), (7, 5), (7, 6), (6, 7)) if s else ((5, -1), (5, 0), (5, 1), (4, 2), (4, 3)))):
            if 0 <= hy + y < fig.h and fig.m[hy + y, hx + x] == 'hair': fig.put(hx + x, hy + y, 'salt', 4 if y < 3 else 3, 13)
    if o.get('halfmask') and view != 'b':
        g = o['halfmask']
        for y in (6, 7, 8, 9):
            for x in (range(1, 13) if f else range(6, 14)):
                if fig.m[hy + y, hx + x] == 'skin': fig.put(hx + x, hy + y, g, (4 if y == 6 else 3) if x < 8 else (3 if y == 6 else 2), 13)
    if o.get('feather'):
        r = o['feather']
        for i, (x, y) in enumerate(((12, 1), (13, 0), (14, -1), (15, -2), (16, -3), (13, 1), (14, 0), (15, -1)) if not s else ((2, 1), (1, 0), (0, -1), (-1, -2), (-2, -2), (1, 1), (0, 0))):
            if 1 <= hx + x < fig.w - 1 and 1 <= hy + y < fig.h: fig.put(hx + x, hy + y, r, 3 if i < 5 else 1, 14)
    if o.get('pins') and view != 'b':
        for (x, y) in (((4, -3), (6, -4), (8, -4), (10, -5)) if f else ((2, -2), (4, -3), (0, -1))):
            if 1 <= hy + y < fig.h: fig.put(hx + x, hy + y, o['pins'], 4, 14)
    if o.get('flower') and view != 'b':
        x, y = (1, 3) if f else (9, 1)
        for (dx, dy) in ((0, -1), (-1, 0), (1, 0), (0, 1)): fig.put(hx + x + dx, hy + y + dy, 'petal_white', 4, 14)
        fig.put(hx + x, hy + y, 'petal_yellow', 2, 14)


def goggles(fig, view, b, lens='crystal_blue'):
    """1.24.0: goggles pushed up on the brow, over the hair or the hat: two round glasses in brass on a dark strap."""
    f = view == 'f'; s = view == 's'; strap = Shp(fig, b.hx, b.hy, 'cloth_black'); y = 2.6
    strap.flat((strap.E(7.0 if not s else 6.0, 2.4, 8.3, 3.0) & strap.R(-3, 1, 17, 4)), 0.45); strap.lay()
    for (cx, rx) in (((3.4, 2.5), (10.6, 2.5)) if f else (((11.6, 2.0),) if s else ())):
        rim = Shp(fig, b.hx, b.hy, 'brass'); rim.ball(rim.E(cx, y, rx, 2.3), cx - 1.0, y - 1.0, rx + .6, 3.0, amb=0.4); rim.lay()
        gl = Shp(fig, b.hx, b.hy, lens); gl.flat(gl.E(cx, y, rx - 1.0, 1.3), 0.55); gl.lay(); fig.put(b.hx + int(cx) - (1 if rx > 2.2 else 0), b.hy + int(y) - 1, 'cloth_white', 4, 13)


# ------------------------------------------------------------------ helms, by grade (src/db.gd GEAR_NAME head): each grander than the last
def helm(fig, tier, view, b):
    if tier >= 100: import art111_zone_sets as Z; return Z.helm(fig, tier - 100, view, b)
    import art111_zone_sets as Z0
    if tier in Z0.GRADE_HELM: return Z0.helm(fig, 0, view, b, spec=Z0.GRADE_HELM[tier])      # 1.2.2: a kettle hat, a pointed helm with a guard over the mouth, a sallet, a closed horned helm
    f = view == 'f'; s = view == 's'; bk = view == 'b'; hx, hy = b.hx, b.hy
    from art92_people_draw import ARMOR
    met = {1: 'wood', 2: 'iron', 3: 'steel', 4: 'mithril', 5: 'leaf_dark', 6: 'gold'}[tier]      # adamant is dark green (HELPER_RULES "Material colors")
    h = Shp(fig, hx, hy, met); acc = []
    dome_face = h.E(7.0, 9.6, 5.6, 4.6) if f else (h.E(10.8, 9.0, 4.6, 5.0) if s else None)
    if tier in (1, 2, 3, 5):
        dome = h.E(7.0 if not s else 6.0, 4.6, 8.2, 7.4) & h.R(-3, -6, 17, 9 if tier != 1 else 6)
        if dome_face is not None: dome &= ~dome_face
        h.ball(dome, 4.5, 0.5, 9.0, 8.0, amb=0.3); h.band(dome, 4.5, 0.5, 9.0, 8.0, dl=0.35 if tier in (3, 5) else 0.25)
    if tier == 1:                                                     # a leather cap: a rolled rim, a stitched seam, flaps over the ears
        rim = h.E(7.0 if not s else 6.0, 5.2, 8.4, 1.6) & h.R(-2, 4, 16, 7); h.ball(rim, 4.0, 4.0, 9.0, 3.0, amb=0.2, k=0.8)
        if f or bk: h.ball(h.R(-1, 5, 1, 10) | h.R(13, 5, 15, 10), 3.0, 6.0, 9.0, 6.0)
        h.line([(7.0, -2.0), (7.0, 4.0)] if not s else [(2.0, 0.0), (8.0, -2.0)], 1)
    if tier in (2, 3):                                                # iron and steel: an open helm with a nasal, cheek guards and a band
        band_m = h.E(7.0 if not s else 6.0, 4.8, 8.6, 1.4) & h.R(-2, 3, 16, 7); h.ball(band_m, 4.0, 3.0, 9.0, 3.0, amb=0.35, k=1.05)
        if f: h.ball(h.R(6, 4, 8, 10), 6.0, 5.0, 3.0, 5.0)              # the nasal
        if f or bk: h.ball(h.R(-1, 5, 2, 11) | h.R(12, 5, 15, 11), 3.0, 6.0, 9.0, 7.0)
        if s: h.ball(h.R(1, 5, 6, 11), 2.0, 6.0, 5.0, 6.0); h.ball(h.R(11, 4, 14, 8), 12.0, 4.0, 3.0, 4.0)
        if tier == 3:                                                 # steel: a red plume standing up off the crest
            pl = Shp(fig, hx, hy, 'berry'); acc.append(pl)
            plume = h.Pg([(5.5, -1.6), (8.5, -1.6), (9.2, -3.6), (7.6, -4.4), (5.6, -4.4), (4.6, -3.2)]) if not s else h.Pg([(3.0, -1.6), (7.0, -2.0), (5.0, -4.0), (0.5, -4.4), (-3.0, -3.4), (0.0, -2.4)])
            pl.ball(plume, 5.6, -4.0, 3.6, 3.0); pl.band(plume, 5.6, -3.4, 3.6, 2.6)
            g = Shp(fig, hx, hy, 'gold'); acc.append(g); g.flat(g.E(7.0 if not s else 6.0, -2.2, 2.0, 0.8), 0.7)
        if tier == 2:
            for (x, y) in ((1.0, 4.6), (13.0, 4.6), (7.0, -1.6)) if not s else ((1.5, 4.6), (9.5, 4.6)): h.line([(x, y), (x, y)], 4)      # rivets
    if tier == 4:                                                     # a mithril circlet: bright, with a sapphire and two little wings
        ring = h.E(7.0 if not s else 6.0, 2.8, 8.0, 1.3) & h.R(-2, 1, 16, 5); h.ball(ring, 4.0, 2.0, 9.0, 2.0, amb=0.55, k=1.1)
        wings = h.Pg([(-1.0, 3.0), (-3.4, -0.6), (-1.6, 0.0), (0.4, 2.0)]) | h.Pg([(15.0, 3.0), (17.4, -0.6), (15.6, 0.0), (13.6, 2.0)]) if not s else h.Pg([(0.0, 3.0), (-3.0, -0.8), (-1.0, 0.0), (1.5, 2.0)])
        h.ball(wings, 4.0, 0.0, 10.0, 4.0, amb=0.55, k=1.1)
        gem = Shp(fig, hx, hy, 'crystal_blue'); acc.append(gem)
        gem.ball(gem.E(7.0 if not s else 12.5, 2.4, 1.6, 1.5), 6.5 if not s else 12.0, 1.6, 2.0, 2.0, amb=0.45)
    if tier == 5:                                                     # adamant: a heavy green-black great helm, a raised brow plate, horns and a crest of green crystal
        guards = (h.R(-1, 5, 15, 12) & h.E(7.0, 6.0, 8.6, 7.4)) if (f or bk) else (h.R(0, 5, 8, 12) & h.E(5.0, 6.0, 7.6, 7.4))
        if dome_face is not None: guards &= ~dome_face
        h.ball(guards, 5.0, 4.0, 9.0, 8.0, amb=0.22)                       # cheek guards down to the jaw
        h.ball(h.E(7.0 if not s else 6.0, 4.4, 8.7, 1.4) & h.R(-2, 3, 16, 6), 3.0, 3.0, 10.0, 3.0, amb=0.62, k=1.1)      # the brow plate, a tone lighter
        h.line([(-2.0, 2.0), (16.0, 2.0)], 1)                           # the seam between the dome and the brow plate
        cr = Shp(fig, hx, hy, 'magic_green'); acc.append(cr); cr.cuts = (0.42, 0.66, 0.9)
        horns = (h.Pg([(0.4, 2.6), (-2.4, 1.4), (-4.4, -1.2), (-4.8, -4.4), (-2.8, -2.2), (0.8, 0.0)]) | h.Pg([(13.6, 2.6), (16.4, 1.4), (18.4, -1.2), (18.8, -4.4), (16.8, -2.2), (13.2, 0.0)])) if not s else \
                h.Pg([(3.4, 1.6), (-0.6, 0.8), (-3.2, -1.8), (-3.6, -4.4), (-1.0, -2.4), (4.2, -0.4)])
        cr.ball(horns, 2.0 if not s else 0.0, -3.0, 9.0 if not s else 6.0, 5.0, amb=0.3)          # crystal horns: dark in the shade, sharp light on top
        if not bk: cr.flat(cr.E(7.0 if not s else 12.6, 4.4, 1.1, 1.0), 0.75)                         # a crystal set in the brow plate
        if f or bk: cr.ball(cr.R(6, -3, 8, 2), 6.4, -2.0, 1.6, 4.0, amb=0.35)                         # a crest of crystal over the dome
    if tier == 6:                                                     # starglass: a gold band set with crystal spires that catch the stars
        g = Shp(fig, hx, hy, 'gold'); acc.append(g)
        g.ball(h.E(7.0 if not s else 6.0, 2.6, 8.2, 1.6) & h.R(-2, 1, 16, 5), 4.0, 1.5, 9.0, 3.0, amb=0.45)
        cr = Shp(fig, hx, hy, 'adamant'); acc.append(cr)                # starglass is the palette's violet (the ramp named 'adamant')
        spires = [(1.0, -1.8, 1.3), (4.0, -3.4, 1.4), (7.0, -4.4, 1.6), (10.0, -3.4, 1.4), (13.0, -1.8, 1.3)] if not s else [(1.0, -1.8, 1.3), (5.0, -4.2, 1.5), (9.0, -2.8, 1.4)]
        for (x, top, w) in spires: cr.ball(cr.Pg([(x - w, 1.6), (x, top), (x + w, 1.6)]), x - 0.6, top + 1.5, 2.0, 3.0, amb=0.45); cr.band(cr.Pg([(x - w, 1.6), (x, top), (x + w, 1.6)]), x - 0.5, top + 1.0, 1.8, 2.6)
        st = Shp(fig, hx, hy, 'magic_gold'); acc.append(st)
        for (x, top, w) in spires[1::2]: st.flat(st.E(x, top + 2.2, 0.6, 0.6), 0.95)
    m = h.lay(contour_onto=(fig.m != '') & (fig.m != met) & (fig.m != 'skin'))
    if tier == 5:                                                     # adamant's shine: a hard little glint high on the dome, the mark of metal
        for (x, y, t) in (((2, -1, 5), (3, -1, 6), (2, 0, 5)) if not s else ((5, -1, 5), (6, -1, 6), (5, 0, 5))):
            if fig.m[hy + y, hx + x] == met: fig.put(hx + x, hy + y, met, t, 12)
    for a in acc: a.lay(contour_onto=(fig.m != '') & (fig.m != a.mat) & (fig.m != met) & (fig.m != 'skin'))
    return m
