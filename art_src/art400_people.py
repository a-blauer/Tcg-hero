"""1.28.0: everybody in the game, in the look of art400_doll.py: the hero in layers, the townspeople, the shopkeepers, collectors, patrons, players and children.

  python3 art400_people.py look <names|crowd|keepers|kids|fine|all> [frames]     draws them to /tmp/clay/people.png
  python3 art400_people.py folk [names]    their sheets (assets/actors/<name>.png) and data/people.json
  python3 art400_people.py hero [words]    the hero's layers (only those with one of the words in their names) and data/humans.json
"""
import sys, os, json, random
from art400_doll import *
import art400_heads as HD
from art92_common import P

OUT = P('assets/actors')
from art400_who import *


def ramps_of(o):
    """Which ramp of the palette each of their parts is painted in."""
    c = {'shirt': 'cloth_white', 'coat': 'cloth_red', 'legs': 'cloth_navy', 'boot': 'leather', 'belt': 'cloth_brown', 'trim': 'brass', 'scarf': 'cloth_teal', 'hat': 'cloth_green', 'eye': 'cloth_brown', 'net': 'fur_cream'}; c.update(o['cols']); c['lip'] = LIP.get(c['skin'], 'cloth_red'); c.setdefault('beard', c['hair'])
    if o.get('hat') == 'veil': c['hat'] = 'straw'
    return c
LIP = {'skin_1': 'cloth_red', 'skin_2': 'cloth_red', 'skin_3': 'cloth_red', 'skin_4': 'leaf_red', 'skin_5': 'leaf_red', 'skin_6': 'leaf_red', 'skin_hobgoblin': 'leaf_red'}
def everyone():
    if 'villager_m01' not in PEOPLE: crowd()
    p = dict(PEOPLE); p.update(KIDS); p.update(FINE); return p
def as_doll(o):
    """A recipe, in the doll's own words."""
    o = dict(o); n = o.get('named') or {}
    if o['build'] == 'child': o['boy'] = o['outfit'] != 'dress' and o['hair'] not in ('twin', 'braid', 'pony')
    if o.get('build') in ('a', 'stout', 'thin', 'tall') and o.get('hat') == 'headscarf': o['hat'] = 'wrap'
    return o


def look(names, poses=(0,), views='fsb', k=5, path='/tmp/clay/people.png', cols=None, faces=False):
    E = everyone(); L = []
    for v in views:
        for n in names:
            o = as_doll(E[n]); r = ramps_of(o)
            for q in poses: L.append(figure(o, v, (POSES + MORE)[q]).image(r))
    sheet(L, cols or len(names) * len(poses), bg=(116, 78, 56, 255), k=k, pad=0).convert('RGB').save(path); print(path, len(L))


def names_of(a):
    E = everyone(); g = {'crowd': [n for n in E if n.startswith('villager')], 'keepers': [n for n in E if n.startswith('keeper') or n in ('wren', 'merchant', 'trader')], 'kids': [n for n in E if n.startswith('child')], 'fine': [n for n in E if n[:6] in ('collec', 'patron')],
         'rivals': [n for n in E if n.startswith('rival')], 'players': [n for n in E if n[:6] in ('player', 'master')], 'all': list(E)}
    out = []
    for w in a: out += g.get(w, [w] if w in E else [])
    return out


# ==================================================================== the townspeople's sheets
def save(img, name): img.save(os.path.join(OUT, name + '.png'))
def one(name): HD.CACHE.clear(); o = as_doll(everyone()[name]); sh = paste(sheet_of(o), ramps_of(o)); save(sh, name); return name, faults(name, sh)
def faults(name, sh):
    """A picture cut off by its edge, or with a piece floating free of the figure."""
    from scipy import ndimage
    a = np.array(sh)[..., 3] > 0; bad = []
    for r in range(sh.height // H):
        for f in range(COLS):
            fr = a[r * H:r * H + H, f * W:f * W + W]
            if fr[0].any() or fr[:, 0].any() or fr[:, -1].any(): bad.append('%s %d,%d cut off' % (name, r, f))
            if ndimage.label(fr, structure=np.ones((3, 3)))[1] != 1: bad.append('%s %d,%d in pieces' % (name, r, f))
    return bad
def one_do(name):
    """The second sheet of somebody: what they do (art400_props.py)."""
    import art400_props as PR
    HD.CACHE.clear(); o = as_doll(everyone()[name]); C = PR.cells(o['build'] == 'child'); L = [figure(o, v, q) for _, v, q in C]; sh = paste([L[i:i + COLS] for i in range(0, len(L), COLS)], ramps_of(o)); full = Image.new('RGBA', (COLS * 32, sh.height)); full.paste(sh, (0, 0)); os.makedirs(os.path.join(OUT, 'do'), exist_ok=True); full.save(os.path.join(OUT, 'do', name + '.png')); return name
def does(names=None):
    from multiprocessing import Pool
    import art400_props as PR
    L = names or [n for n in everyone() if n.startswith(('villager', 'child', 'keeper')) or n in ('wren', 'merchant', 'trader')]
    with Pool(2) as p: list(p.imap_unordered(one_do, L, 3))
    json.dump({'adult': PR.layout(False), 'child': PR.layout(True)}, open(P('data/do.json'), 'w')); print('what', len(L), 'people do:', len(PR.cells(False)), 'pictures each,', len(PR.cells(True)), 'for a child')
def folk(names=None):
    from multiprocessing import Pool
    E = everyone(); L = names or list(E); bad = []
    with Pool(2) as p:
        for n, b in p.imap_unordered(one, L, 4): bad += b
    print('people drawn:', len(L), '; pictures with a fault:', len(bad), bad[:12])
    # data/people.json: for each sheet, the ramps of what a crowd may swap, so the game can dress the same person in other colors
    pj = {'sheets': {}, 'families': CLOTH_FAMILIES, 'ramps': {}, 'women': [n for n, o in E.items() if is_woman(n, o)]}
    for name, o in E.items():
        sw = {}
        for mat in SWAPPABLE:
            rr = o['cols'].get(mat)
            if rr and family(rr) and (mat != 'hat' or o.get('hat')) and (mat != 'scarf' or o.get('neck') == 'scarf') and (mat != 'shirt' or o.get('outfit') != 'robe'):
                if rr in sw.values() or rr in (o['cols'].get('skin'), o['cols'].get('hair')): continue
                sw[mat] = rr
        pj['sheets'][name] = sw
    for fam in CLOTH_FAMILIES.values():
        for rr in fam: pj['ramps'][rr] = [rgbhex(c) for c in PAL.ramp(rr)]; pj.setdefault('edges', {})[rr] = [rgbhex(c) for c in edges(rr)]
    pj['lines'] = sorted({rgbhex(tuple(int(v) for v in c)) for r in json.load(open(P('data/palette.json')))['ramps'] if not r.endswith('_h') for c in edges(r)})      # every color an outline can have (the only ones that are not in the palette)
    json.dump(pj, open(P('data/people.json'), 'w'), indent=1)


# ==================================================================== the hero, in layers
# Every part a player can choose is painted in a KEY color, which the game swaps for the color chosen (src/looks.gd). The outline has two keys of its own to a part.
KEY = {'skin': 'skin_2', 'hair': 'hair_auburn', 'eye': 'cloth_blue', 'shirt': 'cloth_white', 'coat': 'cloth_red', 'legs': 'cloth_navy', 'boot': 'leather', 'scarf': 'cloth_teal', 'trim': 'cloth_yellow', 'belt': 'cloth_brown', 'hat': 'cloth_green', 'lip': 'magic_pink'}
EDGE_KEY = {k: ((10, 2 * i + 2, 6), (14, 2 * i + 2, 10)) for i, k in enumerate(KEY)}
HAIRS = ['short', 'crew', 'buzz', 'sidepart', 'tousled', 'messy', 'spiky', 'slick', 'undercut', 'quiff', 'swept', 'flattop', 'crest', 'topknot', 'receding', 'curtains', 'mullet', 'shaggy', 'lowpony',
         'pony', 'long', 'wavy', 'bob', 'bun', 'buns', 'braid', 'pigtails', 'twin', 'curly', 'afro', 'locs', 'bald']
BEARDS = ['none', 'stubble', 'moustache', 'goatee', 'short', 'chops', 'full', 'long']
OUTFITS = ['vest', 'tunic', 'coat', 'jerkin', 'apron', 'robe', 'dress']
HATS = ['none', 'cap', 'straw', 'bandana', 'hood', 'beanie', 'beret', 'headscarf', 'wizard', 'drover', 'wrap', 'mushroom', 'circlet']
EYES = ['round', 'wide', 'narrow', 'sleepy', 'sharp', 'gentle', 'deep', 'small', 'lashes']; BROWS = ['natural', 'thin', 'thick', 'straight', 'arched', 'stern', 'worried']; NOSES = HD.NOSES
MOUTHS = ['smile', 'calm', 'smirk', 'full', 'small', 'grin', 'frown']; MARKS = ['plain', 'rosy', 'freckles', 'mole', 'scar', 'nosescar', 'lines', 'paint', 'bandage']; EARS = ['round', 'pointed']; EARRINGS = ['none', 'stud', 'hoop', 'drop']; EYEWEAR = ['none', 'glasses', 'specs', 'shades', 'patch', 'monocle']
TIERS = list(range(1, 7)) + list(range(100, 124))
HERO = dict(outfit='vest', neck='scarf', deck=True, hair='bald', arms=False, nose='none')
def key_color(m, t):
    if m in KEY:
        if t in (Pic.EDGE, Pic.LIT): return EDGE_KEY[m][0 if t == Pic.EDGE else 1]
        if m == 'lip': return tones(KEY[m])[{0: 0, 1: 0, 2: 1, 3: 2, 4: 2}[t]] if t < 5 else tones(KEY[m])[0]
        return shade(KEY[m], t)
    return shade(m, t)
def key_image(p, only=None):
    a = np.zeros((p.h, p.w, 4), np.uint8); q = p.full if only is None else p.full & only
    for y, x in zip(*np.nonzero(q)): a[y, x] = (*key_color(p.m[y, x], int(p.t[y, x])), 255)
    return Image.fromarray(a, 'RGBA')
FACE_WIN = {'f': [(x, y) for y in range(HD.ROW - 3, HD.ROW + 7) for x in range(HD.MID - 5, HD.MID + 6)], 's': [(x, y) for y in range(HD.ROW - 3, HD.ROW + 7) for x in range(HD.SX - 3, HD.SX + 6)], 'b': [], 'q': [(x, y) for y in range(HD.ROW - 3, HD.ROW + 7) for x in range(HD.QX - 1, HD.MID + 7)], 'r': []}
SEEN = [('s' if q['lie'] else v, q) for v, q in ALL]                 # (somebody lying down looks the same from every side)
class Layers:
    """The hero of one build: the bare body in every picture, and what each part adds to it."""
    def __init__(s, build): s.b = build; s.O = dict(HERO, build=build); s.body = {}; s.place = {}
    def bodies(s, o, arms=False):
        """The body in every picture, before the head is set on it: [(Pic, where the head goes)]."""
        k = repr((sorted((a, str(b)) for a, b in o.items() if a in ('outfit', 'neck', 'boots', 'deck')), arms))
        if k not in s.body:
            L = []
            for v, q in SEEN: d = Doll(o, q, arms=arms, view=v); sh = d.shot(v); p = Pic.of(sh, d.how, anchor=sh.at(d.T.p(0, 0, 0))); trimmings(p, d, sh, v); L.append((p, head_at(sh, d, v, q)))
            s.body[k] = L
        return s.body[k]
    def forget(s): b = s.bodies(s.O); s.body = {k: x for k, x in list(s.body.items()) if x is b}
    def whole(s, o, parts=('skull',), arms=False, face='bare'):
        out = []
        for (p, (dx, dy, z)), (v, q) in zip(s.bodies(o, arms), SEEN): w = p.copy(); w.lay(HD.head(o, v, q, parts, face), dx, dy, z); w.lines(); out.append((w.laid() if q['lie'] else w).rim())
        return out
    def base(s):
        if not hasattr(s, 'bare'): s.bare = s.whole(s.O)
        return s.bare
    def diff(s, L, skin=True, base=None, soft=False):
        """What these pictures have that the bare body has not. skin: with what it changes on the skin; else only the thing itself, and skin away from the face. soft: where it
        only throws a line on the clothes, that is a see-through dark pixel, for any clothes to be worn under it."""
        out = []; lost = 0
        for (p, b, (v, q), (_, at)) in zip(L, base or s.base(), SEEN, s.bodies(s.O)):
            k = p.full & ((p.m != b.m) | (p.t != b.t)); lost += int((b.full & ~p.full).sum())
            if skin is not True:
                hide = Pic(LW, LW) if q['lie'] else Pic()
                for x, y in FACE_WIN[v]: hide.put(x + at[0], y + at[1] + q['nod'], 'skin', 1, True)
                hide = (hide.laid() if q['lie'] else hide).full
                sk = p.m == 'skin'; k = k & (~sk | ~hide) if skin is False else k & sk & hide
            im = key_image(p, k)
            if soft:
                a = np.array(im); own = (p.m == b.m) & (p.m != 'skin') & (p.t >= 0); a[k & own] = (*INK0, 112); a[k & (p.m == b.m) & (p.m != 'skin') & (p.t < 0)] = 0; im = Image.fromarray(a, 'RGBA')
            out.append(im)
        return stitch(out), lost
    def stamps(s, bits):
        """A layer of pixels set by hand on the face: bits(view, expression, nod) gives them."""
        out = []
        for (v, q), (_, (dx, dy, z)) in zip(SEEN, s.bodies(s.O)):
            p = Pic(LW, LW) if q['lie'] else Pic()
            for x, y, m, t in bits(v, q['expr'], q['nod']): p.put(x + dx, y + dy, m, t, True)
            out.append(key_image(p.laid() if q['lie'] else p))
        return stitch(out), 0
def stitch(L):
    out = Image.new('RGBA', (W * COLS, H * ROWS))
    for i, im in enumerate(L): out.paste(im, (i % COLS * W, i // COLS * H))
    return out
def hero_jobs():
    J = []
    for b in ('a', 'f'):
        t = 'f' if b == 'f' else ''; J += [(b, 'body%s_0' % t)] + [(b, 'body%s_0_%s' % (t, o)) for o in OUTFITS[1:]] + [(b, 'body%s_%d' % (t, n)) for n in TIERS] + [(b, 'boots%s_%d' % (t, n)) for n in TIERS] + [(b, '%s%s%s' % (w, t, x)) for w in ('arms', 'armm', 'armo') for x in ('', '_coat', '_bare')] + [(b, 'face%s_%s' % (t, x)) for x in HD.FACES]
        J += [(b, '%s%s_%s' % (p, t, x)) for p, L in (('eyes', EYES + ['shut']), ('brows', BROWS), ('nose', NOSES), ('mouth', MOUTHS), ('marks', MARKS[1:])) for x in L]
    J += [('a', 'ears_pointed')] + [('a', 'earrings_' + x) for x in EARRINGS[1:]] + [('a', 'hair_%s%s' % (x, l)) for x in HAIRS[:-1] for l in ('', '_low')] + [('a', 'beard_' + x) for x in BEARDS[1:]] + [('a', 'hat_' + x) for x in HATS[1:]] + [('a', 'shade_' + x) for x in HATS[1:]] + [('a', 'helm_%d' % n) for n in TIERS] + [('a', 'eyewear_' + x) for x in EYEWEAR[1:]]
    return J
_LAY = {}
def layer(job):
    b, name = job; s = _LAY.setdefault(b, Layers(b)); O = s.O; part, _, v = name.partition('_'); part = part[:-1] if part[-1] == 'f' and part[:-1] in ('body', 'boots', 'arms', 'armm', 'armo', 'face', 'eyes', 'brows', 'nose', 'mouth', 'marks') else part; lost = 0; fits = lambda **k: dict(O, **k)
    if part == 'body':
        t, _, of = v.partition('_'); o = fits(outfit='a' + t) if t != '0' else fits(outfit=of or 'vest', neck=None if of in ('dress', 'robe') else 'scarf'); im = stitch([key_image(p) for p in s.whole(o)]); s.forget()
    elif part == 'boots': o = fits(boots=int(v)); im, lost = s.diff(s.whole(o)); s.forget()
    elif part in ('arms', 'armm', 'armo'): o = fits(outfit={'': 'vest', 'coat': 'coat', 'bare': 'jerkin'}[v]); base = s.whole(o); im, lost = s.diff(s.whole(o, arms={'arms': True, 'armm': 'main', 'armo': 'off'}[part]), base=base, soft=True)      # (both, or one: the game lays on the arm that hangs and draws the one that holds something)
    elif part == 'face': im, lost = s.diff(s.whole(O, ('skull',), face=v))
    elif part == 'nose':                                             # (side on it is the shape of the face; else it is set by hand)
        im, lost = s.stamps(lambda w, e, n: HD.face_bits(fits(nose=v), w, e, n, ('nose',)) if w in 'fq' else []); side, l2 = s.diff(s.whole(fits(nose=v), ('skull', 'nose')))
        for i, (w, _) in enumerate(SEEN):
            if w == 's': c = (i % COLS * W, i // COLS * H); im.paste(side.crop((*c, c[0] + W, c[1] + H)), c)
    elif part in ('eyes', 'brows', 'mouth', 'marks'): im, lost = s.stamps(lambda w, e, n: HD.face_bits(fits(**{part: v}), w, e if v != 'shut' else '', n, (part,)))
    elif part == 'ears': im, lost = s.diff(s.whole(fits(ears='pointed'), ('skull', 'ears')))
    elif part == 'earrings': im, lost = s.stamps(lambda w, e, n: HD.earring_bits(fits(earrings=v), w, n))
    elif part == 'eyewear': im, lost = s.stamps(lambda w, e, n: HD.eyewear_bits(fits(eyewear=v), w, n))
    elif part == 'hair': st, _, low = v.partition('_'); im, lost = s.diff(s.whole(fits(hair=st, **({'hat': 'low'} if low else {})), ('skull', 'hair')), False, soft=True)
    elif part == 'beard': im, lost = s.diff(s.whole(fits(beard=v), ('skull', 'beard')), 'only') if v == 'stubble' else s.diff(s.whole(fits(beard=v), ('skull', 'beard')), False, soft=True)      # (stubble is a darker jaw, no hair)
    elif part == 'hat': im, lost = s.diff(s.whole(fits(hat=v), ('skull', 'hat')), False, soft=True)
    elif part == 'shade': im, lost = s.diff(s.whole(fits(hat=v), ('skull', 'hat')), 'only')
    elif part == 'helm': im, lost = s.diff(s.whole(fits(helm=int(v)), ('skull', 'helm')), False, soft=True)
    full = bool(np.array(im)[..., 3].any())
    if full: save(im, 'hero_' + name)
    return name, full, lost
def hero(only=None):
    from multiprocessing import Pool
    J = [j for j in hero_jobs() if not only or any(k in 'hero_' + j[1] for k in only)]; empty = []; lost = 0
    with Pool(2) as p:
        for n, full, l in p.imap_unordered(layer, sorted(J, key=lambda j: j[0]), 6):
            lost += l
            if not full: empty.append(n)
    print('hero layers drawn:', len(J), '; with nothing in them:', [n for n in empty if not n.startswith('shade_')], '; pixels a layer wanted to take away:', lost)
    shades = [h for h in HATS[1:] if 'shade_' + h not in empty] if not only else None
    if shades is not None: data(shades); whole_hero()
def whole_hero():
    """hero_full: the first look, in its own colors, for places that only want a figure."""
    o = dict(HERO, build='a', hair='short', arms=True, nose='straight', face='oval', cols=dict(KEY)); L = [figure(o, v, q).image(dict(KEY, lip='cloth_red')) for v, q in ALL]; full = stitch(L); save(full, 'hero_full')
    for name in ('tamer', 'tamer_body'):                             # the old 32 x 32 sheets (only the title art reads them)
        small = Image.new('RGBA', (544, 96))
        for r in range(3):
            for f in range(17): small.alpha_composite(full.crop((f * W, r * H + 5, f * W + W, r * H + 37)), (f * W, r * 32))
        save(small, name)


# ==================================================================== data/humans.json
def data(shades):
    from art92_people import SWATCH, LIPS, LIP_OF, LEGACY, tones_of       # (the swatches a player chooses from, and what the colors of saves from before 0.92.0 became)
    old = json.load(open(P('data/humans.json'))); d = dict(old); hx = lambda c: rgbhex(tuple(int(v) for v in c))
    d['shoulders'] = shoulders('a'); d['shoulders_f'] = shoulders('f'); d['fists'] = fists('a'); d['fists_f'] = fists('f'); d['shades'] = shades; d['rows'] = ROWS; d['hip'] = list(HIP); d.pop('scale', None)
    d['edge_keys'] = {k: [hx(c) for c in v] for k, v in EDGE_KEY.items()}; d['edges'] = {r: [hx(c) for c in edges(r)] for g, L in SWATCH.items() for r in L if g != 'lip'}
    import art400_armor as AR
    for r in list(KEY.values()) + [AR.boots(t)[0] for t in TIERS]: d['edges'].setdefault(r, [hx(c) for c in edges(r)]); d['tones'].setdefault(r, tones_of(r))
    d['boot_of'] = {str(t): AR.boots(t)[0] for t in TIERS}             # what each pair of boots is made of
    import re
    src = open(P('src/looks.gd')).read(); own = re.findall(r'\["(\w+)"', src[src.index('const ZONE_MATS'):src.index('const ZONE_SHAPE')]); pl = open(P('src/player.gd')).read(); grades = [x for n in ('SLEEVE_RAMP', 'GLOVE_RAMP') for x in re.search('const %s := \\[(.*?)\\]' % n, pl).group(1).replace('"', '').split(', ') if x]
    for r in sorted(set(own + grades)): d['edges'].setdefault(r, [hx(c) for c in edges(r)]); d['tones'].setdefault(r, tones_of(r))      # (1.29.0: a hanging arm in armor: Looks.arm_look)
    json.dump(d, open(P('data/humans.json'), 'w')); print('data/humans.json written; hats that shade the brow:', shades)


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if what == 'look': look(names_of(sys.argv[2].split(',')), [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else (0,), k=int(sys.argv[4]) if len(sys.argv) > 4 else 5)
    if what == 'folk': folk(names_of(sys.argv[2:]) if len(sys.argv) > 2 else None)
    if what == 'hero': hero(sys.argv[2:] or None)
    if what == 'does': does(names_of(sys.argv[2:]) if len(sys.argv) > 2 else None)
