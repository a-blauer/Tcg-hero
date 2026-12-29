# 0.92.0: TCG Hero's people, redrawn to the art guide: the hero in layers, every townsperson, the merchant and the trader, and children.
# Writes (assets/actors): hero_body[f]_<0..6>[_tunic|_coat|_dress].png, hero_arms[f][_coat].png, hero_boots[f]_<1..6>.png,
# hero_hair_<style>[_low].png, hero_beard_<style>.png, hero_hat_<hat>.png, hero_helm_<1..6>.png, hero_full.png, tamer.png, tamer_body.png,
# villager_<a..l>.png, villager_m01..m48.png, merchant.png, trader.png, child_<a..h>.png; and data/humans.json (the look's swatches, now palette
# ramps, with a table that turns an old save's colours into them; where the shoulders are in every frame) and data/people.json (each
# townsperson's clothes ramps, so a crowd can be varied by swapping whole ramps instead of tinting).
#   python3 art92_people.py [hero|folk|kids|data|all] (default all)
import sys, json, random
from art92_people_draw import *

OUT = P('assets/actors')
HERO = dict(build='a', outfit='vest', neck='scarf', deck=True, hair='pony', arms=False, feats=(), face='bare')      # 1.27.0: the bodies have no face, and the narrowest jaw there is: both are laid over them
FACED = dict(feats=FEATS, face='oval', eyes='round', brows='natural', mouth='smile', marks='plain')      # the face the rest is drawn against (a nose by build)
HAIRS = ['short', 'crew', 'buzz', 'sidepart', 'tousled', 'messy', 'spiky', 'slick', 'undercut', 'quiff', 'swept', 'flattop', 'crest', 'topknot', 'receding', 'curtains', 'mullet', 'shaggy', 'lowpony',
         'pony', 'long', 'wavy', 'bob', 'bun', 'buns', 'braid', 'pigtails', 'twin', 'curly', 'afro', 'locs', 'bald']      # 0.92.11: twelve more. 1.1.2: eight more (HAIR_112). 1.27.0: in the order the creator shows them, short to long
BEARDS = ['none', 'stubble', 'moustache', 'goatee', 'short', 'chops', 'full', 'long']
OUTFITS = ['vest', 'tunic', 'coat', 'jerkin', 'apron', 'robe', 'dress']      # 1.1.2: three more
NECK = {'dress': None, 'robe': None}                                 # what is at the neck in each (else the scarf)
HATS = ['none', 'cap', 'straw', 'bandana', 'hood', 'beanie', 'beret', 'headscarf', 'wizard', 'drover', 'wrap', 'mushroom', 'circlet']      # 1.27.0: the last four
EYES, BROWS, NOSES, MOUTHS, MARKS = EYES_ALL, BROWS_ALL, NOSES_ALL, MOUTHS_ALL, MARKS_ALL      # 0.92.11, and 1.27.0: the parts of a face (art92_people_heads.py has them drawn)
EARS_ALL = ['round', 'pointed']; EARRINGS = ['none', 'stud', 'hoop', 'drop']
EYEWEAR_ALL = ['none'] + EYEWEAR
KEYED = set(KEY)                       # the hero's colours are the player's: their silhouette line is always ink

# ------------------------------------------------------------------ the look's swatches: palette ramps
SWATCH = {
    'skin': ['skin_1', 'skin_2', 'skin_3', 'skin_hobgoblin', 'skin_4', 'skin_5', 'skin_6', 'stone_warm', 'skin_goblin', 'adamant'],
    'hair': ['hair_auburn', 'hair_blond', 'fur_cream', 'hair_brown', 'wood_dark', 'hair_black', 'hair_gray', 'salt', 'hair_ginger', 'cloth_pink',
             'cloth_blue', 'cloth_green', 'cloth_purple', 'cloth_teal'],
    'eye': ['cloth_blue', 'cloth_green', 'cloth_brown', 'hair_black', 'cloth_purple', 'gold', 'cloth_red', 'cloth_teal'],
    'cloth': ['cloth_white', 'cloth_red', 'cloth_navy', 'cloth_teal', 'cloth_yellow', 'leather', 'cloth_brown', 'berry', 'reed', 'cloth_purple',
              'cloth_blue', 'cloth_orange', 'cloth_pink', 'cloth_black', 'cloth_gray', 'fur_cream', 'ice', 'cloth_green'],
    'lip': ['lip_natural', 'lip_rose', 'lip_coral', 'lip_red', 'lip_berry', 'lip_plum'],      # 1.27.0. The natural ones go with the skin (LIP_OF)
}
tri = lambda ramp, a, b, c: [rgbhex(PAL.ramp(ramp)[i]) for i in (a, b, c)]                    # dark, middle, light
LIPS = {'lip_rose': tri('cloth_pink', 1, 2, 3), 'lip_coral': tri('petal_red', 2, 3, 4), 'lip_red': tri('petal_red', 1, 2, 3), 'lip_berry': tri('berry', 0, 1, 3), 'lip_plum': tri('petal_violet', 0, 1, 2)}
LIP_OF = {'skin_1': tri('cloth_red', 2, 3, 4), 'skin_2': tri('cloth_red', 2, 3, 4), 'skin_3': tri('cloth_red', 1, 2, 3), 'skin_4': tri('leaf_red', 1, 2, 3), 'skin_5': tri('leaf_red', 1, 2, 3), 'skin_6': tri('leaf_red', 1, 2, 3),
          'skin_hobgoblin': tri('leaf_red', 1, 2, 3), 'skin_goblin': tri('leaf_red', 2, 3, 4), 'stone_warm': tri('clay', 1, 2, 3), 'adamant': tri('magic_pink', 1, 2, 3)}
# the swatches a look was made of before 0.92.0 (hex colours) and the ramp each became
LEGACY = {
    'skin': {'#fbe0c8': 'skin_1', '#f0c29c': 'skin_2', '#e2a878': 'skin_2', '#c98a5c': 'skin_3', '#a86c42': 'skin_4', '#84502e': 'skin_5', '#5e3820': 'skin_6',
             '#d8c0a8': 'stone_warm', '#b8d0a0': 'skin_goblin', '#c0b0e0': 'adamant'},
    'hair': {'#a8502a': 'hair_auburn', '#d8a040': 'hair_blond', '#f0d890': 'fur_cream', '#6a4028': 'hair_brown', '#3a2a22': 'wood_dark', '#1e1a22': 'hair_black',
             '#8a8a92': 'hair_gray', '#e8e4e0': 'salt', '#c0392b': 'hair_ginger', '#e87aa8': 'cloth_pink', '#4a8ad0': 'cloth_blue', '#4aa870': 'cloth_green',
             '#8a5ad0': 'cloth_purple', '#2ab0b8': 'cloth_teal'},
    'eye': {'#3f6fb0': 'cloth_blue', '#3a8a5a': 'cloth_green', '#7a5230': 'cloth_brown', '#2a2a32': 'hair_black', '#8a5ad0': 'cloth_purple', '#c08a2a': 'gold',
            '#b83a3a': 'cloth_red', '#3ab0b8': 'cloth_teal'},
    'cloth': {'#efe4c8': 'fur_cream', '#b8482a': 'cloth_red', '#3a5466': 'cloth_navy', '#2f8a84': 'cloth_teal', '#e8b230': 'cloth_yellow', '#6a4630': 'leather',
              '#7a5232': 'cloth_brown', '#8a2a3a': 'berry', '#4a6a3a': 'reed', '#5a4a8a': 'cloth_purple', '#3a6ab0': 'cloth_blue', '#d87a3a': 'cloth_orange',
              '#c85a8a': 'cloth_pink', '#2a2a32': 'cloth_black', '#9aa2b0': 'cloth_gray', '#f6f0e8': 'cloth_white', '#7ab0d8': 'ice', '#a0c070': 'cloth_green',
              '#5f7a52': 'cloth_green'},
}
# which five steps of a longer ramp a swatch uses (line, shade, mid, light, highlight)
WINDOW = {6: [0, 1, 2, 3, 5], 7: [0, 2, 3, 4, 6], 8: [0, 2, 4, 5, 7]}
STEPS = {'adamant': [1, 2, 3, 4, 5], 'gold': [0, 1, 2, 3, 4], 'stone_warm': [0, 1, 2, 3, 4]}


def tones_of(ramp, skin=False):
    """The five colours a swatch paints a part in, darkest (its line) first, then [line] again: [line, shade, mid, light, highlight, line].
    0.92.0 (round 2): a skin's sixth tone is its blush (BLUSH in art92_people_kit.py), swapped with the rest of the skin."""
    r = [rgbhex(c) for c in PAL.ramp(ramp)]; st = STEPS.get(ramp, WINDOW.get(len(r), list(range(5))))
    t = [r[i] for i in st]
    return t + [rgbhex(PAL.col(*BLUSH.get(ramp, ('berry', 4))))] if skin else t + [t[0]]


# ------------------------------------------------------------------ sheets
def sheet(o, **kw):
    return frame_sheet([[figure(o, v, f, **kw).render(keyed=kw.get('keyed')) for f in range(17)] for v in VIEWS])


def save(img, name):
    img.save(os.path.join(OUT, name + '.png'))


def S(o, parts, low=False): return frame_sheet([[figure(o, v, f, parts=parts, low=low).render(keyed=KEYED) for f in range(17)] for v in VIEWS])
BARE = ('body', 'head')


def faced(build='a', **kw): return dict(HERO, build=build, **dict(FACED, nose='button' if build == 'f' else 'straight', **kw))


def hero(only=None):
    """The hero's layers. Each layer is what it adds to the body (diff_layer), so a body and its layers laid up give exactly the dressed figure; colors are
    keys, swapped by the game for the player's look. 1.27.0: the bodies have no face: every part of it is a layer (Looks.face_parts lays them in order: the shape
    of the face, ears, the shade of a hat's brim, marks, nose, mouth, earrings, brows, eyes, what is worn over the eyes). only: write just the layers with one
    of these words in their names."""
    lost = 0; n_ = 0
    def put(name, make):
        nonlocal lost, n_
        if only and not any(k in name for k in only): return
        im, n = make(); lost += n; n_ += 1; save(im, name)
        if not np.array(im)[..., 3].any(): print('  EMPTY LAYER', name)
    lay = lambda under, over, parts=BARE, low=False: (lambda: diff_layer(memo(under), S(over, parts, low)))
    known = {}
    def memo(o):
        k = repr(sorted(o.items(), key=str))
        if k not in known: known[k] = S(o, BARE)
        return known[k]
    for bf, b in (('', 'a'), ('f', 'f')):
        H0 = dict(HERO, build=b); no = dict(H0, face='oval'); put('hero_body%s_0' % bf, lambda: (S(H0, BARE), 0))
        for of in OUTFITS[1:]: put('hero_body%s_0_%s' % (bf, of), lambda: (S(dict(H0, outfit=of, neck=NECK.get(of, 'scarf')), BARE), 0))
        for tier in list(range(1, 7)) + list(range(100, 124)): put('hero_body%s_%d' % (bf, tier), lambda: (S(dict(H0, outfit='a%d' % tier), BARE), 0)); put('hero_boots%s_%d' % (bf, tier), lay(H0, dict(H0, boots=tier)))
        put('hero_arms%s' % bf, lay(H0, dict(H0, arms=True), BARE + ('arms',)))
        for of, tag in (('coat', 'coat'), ('jerkin', 'bare')): put('hero_arms%s_%s' % (bf, tag), lay(dict(H0, outfit=of), dict(H0, outfit=of, arms=True), BARE + ('arms',)))
        for v in FACES: put('hero_face%s_%s' % (bf, v), lay(H0, dict(H0, face=v)))
        for part, L in (('eyes', EYES + ['shut']), ('brows', BROWS), ('nose', NOSES), ('mouth', MOUTHS), ('marks', MARKS[1:])):
            for v in L: put('hero_%s%s_%s' % (part, bf, v), lay(no, dict(no, feats=(part,), hair='short', **{part: v})))
    no = dict(HERO, face='oval'); put('hero_ears_pointed', lay(no, dict(no, ears='pointed'), BARE + ('ears',)))
    for v in EARRINGS[1:]: put('hero_earrings_%s' % v, lay(no, dict(no, earrings=v), BARE + ('ears',)))
    f = faced()
    for st in HAIRS[:-1]:
        for low in (False, True): put('hero_hair_%s%s' % (st, '_low' if low else ''), lay(f, dict(f, hair=st), BARE + ('hair',), low))
    for st in BEARDS[1:]: put('hero_beard_%s' % st, lay(f, dict(f, beard=st), BARE + ('beard',)))
    for h in HATS[1:]:                                                 # the shade a brim throws lies under the face, the hat over it
        def shade(under):
            im, n = diff_layer(memo(no), S(dict(no, hat=h), BARE + ('hat',))); a = np.array(im); skin = np.isin([rgbhex(c) for c in a[..., :3].reshape(-1, 3)], tones_of(KEY['skin'], True)[:5]).reshape(a.shape[:2]) & (a[..., 3] > 0) & (np.array(memo(no))[..., 3] > 0); a[~skin if under else skin] = 0; return Image.fromarray(a, 'RGBA'), 0 if under else n
        put('hero_hat_%s' % h, lambda: shade(False))
        if h in SHADES: put('hero_shade_%s' % h, lambda: shade(True))
    for tier in list(range(1, 7)) + list(range(100, 124)): put('hero_helm_%d' % tier, lay(f, dict(f, helm=tier), BARE + ('helm',)))
    for w in EYEWEAR: put('hero_eyewear_%s' % w, lay(f, dict(f, eyewear=w), BARE + ('eyewear',)))
    if not only:
        full = _with(S(faced(), BARE), 'hero_hair_pony', 'hero_arms'); save(full, 'hero_full')
        # the old 32 x 32 sheets (only the title art reads them now): the same figure, rows 7 to 38 of each frame
        for name, im in (('tamer', full), ('tamer_body', _with(S(faced(), BARE), 'hero_hair_pony'))):
            small = Image.new('RGBA', (544, 96))
            for r in range(3):
                for f_ in range(17): small.alpha_composite(im.crop((f_ * W, r * H + 7, f_ * W + W, r * H + 39)), (f_ * W, r * 32))
            save(small, name)
    print('hero layers written:', n_, '; pixels a layer wanted to take away:', lost)


SHADES = ('cap', 'straw', 'wizard', 'drover')                         # hats with a brim that shades the brow


def _with(base, *layers):
    im = base.copy()
    for l in layers: im.alpha_composite(Image.open(os.path.join(OUT, l + '.png')))
    return im


def shoulders(build):
    """Where the two shoulders are in every frame, for the arms the game draws: [view][frame] = [main x, y, other x, y], x the left pixel of a
    2 px arm measured from the figure's middle, y the row measured from the soles' row (so -16 is 16 rows above the feet)."""
    out = []
    for v in VIEWS:
        row = []
        for f in range(17):
            b = Body(v, f, build, HERO); s = b.shoulders(); row.append([s[0][0], s[0][1] - GROUND, s[1][0], s[1][1] - GROUND])
        out.append(row)
    return out


def data():
    """data/humans.json: the look's keys and swatches (palette ramps), the tones of each, the old colours' new names, the shoulders."""
    keys = {slot: tones_of(r, slot == 'skin') for slot, r in KEY.items()}
    keys = {('hair' if s == 'hair' else s): v for s, v in keys.items()}
    tones = {}
    for g, grp in SWATCH.items():
        for r in grp:
            if g == 'lip': t = LIPS.get(r, LIP_OF['skin_2']); tones[r] = [t[0], t[1], t[2], t[2], t[2], t[0]]
            else: tones[r] = tones_of(r, g == 'skin')
    for r in KEY.values(): tones.setdefault(r, tones_of(r))
    legacy = {}
    for grp in LEGACY.values(): legacy.update(grp)
    seen = {}
    for k, ts in keys.items():
        for c in ts[:5]:
            if c in seen and seen[c] != k: print('  KEY CLASH', c, k, seen[c])
            seen[c] = k
    LIP_OF_ = {k: [t[0], t[1], t[2], t[2], t[2], t[0]] for k, t in LIP_OF.items()}
    d = dict(scale=1.2, keys=keys, swatch=SWATCH, tones=tones, legacy=legacy, shoulders=shoulders('a'), shoulders_f=shoulders('f'), hairs=HAIRS, beards=BEARDS,
             outfits=OUTFITS, hats=HATS, eyes=EYES, marks=MARKS, eyewear=EYEWEAR_ALL, faces=FACES, brows=BROWS, noses=NOSES, mouths=MOUTHS, ears=EARS_ALL, earrings=EARRINGS, shades=list(SHADES), lip_of=LIP_OF_, default=dict(KEY, lip='lip_natural'), children=sorted(KIDS), arm_len=6)
    json.dump(d, open(P('data/humans.json'), 'w'))
    print('data/humans.json written:', len(tones), 'swatch ramps,', len(legacy), 'old colours mapped')


# ------------------------------------------------------------------ townsfolk
# Every townsperson: build, outfit, hair, beard, hat, neck, old, and cols (material -> ramp). 'swap': which materials the game may swap
# for others of the same kind to vary a crowd (data/people.json); never skin or hair.
def F(build, outfit, hair, cols, **kw): return dict(build=build, outfit=outfit, hair=hair, cols=cols, arms=True, **kw)


# 0.92.0 (round 2): a face must stay apart from its hair under the night light map (src/lighting.gd NIGHT.city multiplies everything).
NIGHT_CITY = (0.25, 0.26, 0.41)
def _night_luma(ramp, tones):
    out = []
    for t in tones:
        c = PAL.col(ramp, min(t, len(PAL.ramp(ramp)) - 1))
        lin = [((v * k / 255.0 + 0.055) / 1.055) ** 2.4 if v * k / 255.0 > 0.04045 else v * k / 255.0 / 12.92 for v, k in zip(c[:3], NIGHT_CITY)]
        out.append(0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2])
    return sum(out) / len(out)
def night_apart(skin, hair):
    """True when a face (the skin's middle tones) and its hair (its lit tones) differ enough in value at night: two dark ones need more apart,
    since the dark features and the line between them vanish on dark colours; two light ones keep those and read anyway."""
    ls = _night_luma(skin, (2, 3)); lh = _night_luma(hair, (1, 2, 3)); k = max(ls, lh) / max(1e-6, min(ls, lh))
    return k >= (1.4 if max(ls, lh) < 0.012 else 1.15)
PEOPLE = {
 'villager_a': F('a', 'tunic', 'short', dict(skin='skin_3', hair='wood_dark', coat='reed', legs='cloth_brown', boot='leather', belt='bark', trim='brass', hat='straw', eye='cloth_brown'), hat='straw'),
 'villager_b': F('f', 'dress', 'pony', dict(skin='skin_1', hair='hair_blond', coat='clay', shirt='cloth_white', legs='cloth_brown', boot='leather', belt='cloth_brown', trim='cloth_white', eye='cloth_blue'), neck='collar'),
 'villager_c': F('thin', 'vest', 'short', dict(skin='skin_4', hair='hair_gray', shirt='ice', coat='cloth_navy', legs='cloth_gray', boot='cloth_black', belt='bark_dark', trim='silver', hat='reed', eye='slate'), hat='cap', neck='collar', beard='short', old=1, glasses='gold'),
 'villager_d': F('stout', 'apron', 'curly', dict(skin='skin_6', hair='hair_gray', shirt='fur_cream', coat='leather', legs='bark_dark', boot='bark_dark', belt='wood_dark', trim='brass', eye='cloth_brown'), beard='full', old=1),
 'villager_e': F('f', 'coat', 'long', dict(skin='skin_2', hair='hair_brown', shirt='cloth_white', coat='cloth_blue', legs='cloth_black', boot='leather', belt='cloth_brown', trim='gold', scarf='cloth_yellow', eye='cloth_green'), neck='scarf'),
 'villager_f': F('f', 'tunic', 'bun', dict(skin='skin_5', hair='hair_black', coat='cloth_pink', shirt='cloth_white', legs='cloth_purple', boot='leather', belt='wood_dark', trim='gold', eye='cloth_brown'), neck='collar'),
 'villager_g': F('a', 'vest', 'messy', dict(skin='skin_1', hair='hair_ginger', shirt='fur_cream', coat='cloth_green', legs='cloth_brown', boot='leather', belt='wood_dark', trim='brass', scarf='cloth_orange', eye='cloth_green'), neck='scarf', freckles=True, patch=True),
 'villager_h': F('stout', 'robe', 'bald', dict(skin='skin_3', hair='salt', coat='cloth_brown', trim='gold', boot='leather', legs='cloth_brown', eye='slate'), beard='full', old=1),
 'villager_i': F('f', 'dress', 'braid', dict(skin='skin_6', hair='hair_black', coat='cloth_teal', shirt='cloth_white', boot='bark_dark', trim='gold', legs='cloth_brown', belt='wood_dark', eye='cloth_brown')),
 'villager_j': F('tall', 'coat', 'swept', dict(skin='skin_2', hair='fur_cream', shirt='cloth_white', coat='berry', legs='cloth_black', boot='cloth_black', belt='cloth_black', trim='silver', eye='cloth_blue'), neck='collar', eyes='narrow'),
 'villager_k': F('stout_f', 'apron', 'bob', dict(skin='skin_4', hair='hair_brown', shirt='ice', coat='cloth_white', legs='cloth_navy', boot='leather', belt='cloth_brown', trim='brass', eye='gold', hat='cloth_red'), hat='headscarf'),
 'villager_l': F('f', 'tunic', 'twin', dict(skin='skin_1', hair='cloth_pink', coat='cloth_purple', shirt='cloth_white', legs='cloth_black', boot='leather', belt='cloth_brown', trim='gold', scarf='cloth_yellow', eye='cloth_purple'), neck='scarf'),
 'merchant': F('stout', 'robe', 'long', dict(skin='skin_3', hair='salt', coat='berry', trim='gold', boot='cloth_purple', legs='cloth_purple', hat='cloth_purple', eye='slate'), hat='wizard', beard='full', old=1),
 'trader': F('a', 'coat', 'short', dict(skin='skin_4', hair='hair_black', shirt='fur_cream', coat='leather', legs='bark_dark', boot='bark_dark', belt='wood_dark', trim='brass', scarf='cloth_red', hat='rust', eye='cloth_brown'), neck='scarf', hat='cap', deck=True),
}
SWAPPABLE = ['coat', 'legs', 'scarf', 'hat', 'shirt']        # what a crowd may vary (by whole ramps, kind for kind)
CLOTH_FAMILIES = {                                          # ramps a swapped part may become, by how light it is: bright cloth, dark cloth, pale cloth
    'bright': ['cloth_red', 'cloth_orange', 'cloth_yellow', 'cloth_green', 'cloth_teal', 'cloth_blue', 'cloth_purple', 'cloth_pink', 'berry', 'reed', 'clay', 'leather'],
    'dark': ['cloth_navy', 'cloth_brown', 'cloth_black', 'cloth_gray', 'bark_dark', 'wood_dark', 'cloth_purple', 'leather'],
    'pale': ['cloth_white', 'fur_cream', 'ice', 'salt', 'cloth_gray'],
}


def family(ramp):
    for k in ('pale', 'dark', 'bright'):
        if ramp in CLOTH_FAMILIES[k]: return k
    return None


def crowd():
    """Forty-eight more, so a crowd is a crowd: builds, ages, skins and hair of every kind, and clothes that go together."""
    r = random.Random(4242)
    skins = ['skin_1', 'skin_2', 'skin_3', 'skin_4', 'skin_5', 'skin_6', 'skin_hobgoblin']
    hairs_n = ['hair_auburn', 'hair_blond', 'fur_cream', 'hair_brown', 'wood_dark', 'hair_black', 'hair_ginger', 'hair_brown', 'hair_black']
    bright = CLOTH_FAMILIES['bright']; dark = CLOTH_FAMILIES['dark']; pale = CLOTH_FAMILIES['pale']
    for i in range(48):
        fem = i % 2 == 0; old = r.random() < 0.22
        build = r.choice(['f', 'f', 'stout_f', 'f'] if fem else ['a', 'stout', 'thin', 'tall', 'a'])
        of = r.choice(['dress', 'dress', 'tunic', 'coat', 'apron', 'vest'] if fem else ['tunic', 'vest', 'coat', 'apron', 'vest', 'robe'])
        hair = r.choice(['pony', 'long', 'bob', 'bun', 'braid', 'curly', 'twin', 'long', 'swept'] if fem else ['short', 'messy', 'crest', 'swept', 'curly', 'short', 'bald', 'pony'])
        if old and hair in ('twin', 'crest'): hair = 'bun' if fem else 'short'
        cols = dict(skin=r.choice(skins), hair='hair_gray' if old and r.random() < 0.7 else ('salt' if old else r.choice(hairs_n)), coat=r.choice(bright), shirt=r.choice(pale),
                    legs=r.choice(dark), boot=r.choice(['leather', 'bark_dark', 'wood_dark', 'cloth_black']), belt=r.choice(['wood_dark', 'cloth_brown', 'bark_dark']), trim=r.choice(['brass', 'gold', 'silver']),
                    scarf=r.choice(bright), eye=r.choice(['cloth_blue', 'cloth_green', 'cloth_brown', 'hair_black', 'slate']))
        if cols['scarf'] == cols['coat']: cols['scarf'] = r.choice(pale)
        o = F(build, of, hair, cols, neck=r.choice([None, 'collar', 'scarf']), old=1 if old else 0)
        if not fem and hair != 'bald' and r.random() < (0.55 if old else 0.3): o['beard'] = r.choice(['short', 'full'])
        if not fem and hair == 'bald': o['beard'] = r.choice(['full', 'short', 'none'])
        if r.random() < 0.36 and hair not in ('bun', 'twin'):
            o['hat'] = r.choice((['straw', 'cap', 'bandana', 'hood', 'beanie', 'beret', 'headscarf'] if fem else ['straw', 'cap', 'bandana', 'hood', 'beanie', 'beret']) if of != 'robe' else ['hood']); cols['hat'] = 'straw' if o['hat'] == 'straw' else r.choice(bright + dark)
        if r.random() < (0.35 if old else 0.12): o['glasses'] = r.choice(['gold', 'iron', 'wood_dark'])
        if not old and r.random() < 0.22: o['freckles'] = True
        if r.random() < 0.18: o['patch'] = True
        o['eyes'] = 'sleepy' if old and r.random() < 0.5 else r.choice(['round', 'round', 'round', 'narrow'])
        if not fem and o.get('beard', 'none') == 'none' and r.random() < 0.15: o['beard'] = 'moustache'
        if cols['skin'] in ('skin_5', 'skin_6') and cols['hair'] in ('hair_black', 'wood_dark') and r.random() < 0.5: cols['hair'] = r.choice(['hair_brown', 'hair_auburn', 'hair_gray'])
        if not night_apart(cols['skin'], cols['hair']):                  # keep a face apart from its hair at night (its own die, so the rest of the crowd stays)
            d = random.Random(900 + i)
            pick = (['hair_gray', 'salt'] if old else []) + (['hair_black'] if d.random() < 0.6 else []) + d.sample(['hair_black', 'hair_brown', 'hair_auburn', 'hair_ginger', 'hair_blond', 'wood_dark', 'fur_cream'], 7)
            cols['hair'] = next(h for h in pick if night_apart(cols['skin'], h))
        if not fem and hair == 'pony': o['hair'] = {33: 'short', 39: 'messy'}.get(i, 'lowpony')      # 1.25.0: a tail high on the side is a girl's, and the player took two bearded men for women
        PEOPLE['villager_m%02d' % (i + 1)] = o
    for n in ('villager_m16', 'villager_m38'): PEOPLE[n]['beard'] = 'stubble'      # 1.27.0: two young men with a tail at the nape, and a woman with her hair cut short: nobody should have to look twice
    PEOPLE['villager_m39']['earrings'] = 'hoop'


KIDS = {
 'child_a': F('child', 'tunic', 'messy', dict(skin='skin_2', hair='hair_brown', coat='cloth_green', legs='cloth_brown', boot='leather', belt='wood_dark', trim='brass', eye='cloth_brown')),
 'child_b': F('child', 'dress', 'twin', dict(skin='skin_1', hair='hair_blond', coat='cloth_pink', shirt='cloth_white', legs='cloth_brown', boot='leather', belt='cloth_brown', trim='cloth_white', eye='cloth_blue')),
 'child_c': F('child', 'vest', 'short', dict(skin='skin_5', hair='hair_black', shirt='fur_cream', coat='cloth_blue', legs='cloth_navy', boot='bark_dark', belt='wood_dark', trim='brass', eye='cloth_brown'), neck='scarf'),
 'child_d': F('child', 'tunic', 'pony', dict(skin='skin_3', hair='hair_ginger', coat='cloth_yellow', legs='cloth_navy', boot='leather', belt='cloth_brown', trim='brass', eye='cloth_green')),
 'child_e': F('child', 'dress', 'bob', dict(skin='skin_6', hair='hair_black', coat='cloth_purple', shirt='cloth_white', legs='cloth_black', boot='leather', belt='cloth_brown', trim='gold', eye='cloth_brown')),
 'child_f': F('child', 'tunic', 'flattop', dict(skin='skin_4', hair='wood_dark', coat='cloth_red', legs='cloth_brown', boot='bark_dark', belt='wood_dark', trim='brass', eye='cloth_brown')),
 'child_g': F('child', 'vest', 'swept', dict(skin='skin_2', hair='fur_cream', shirt='cloth_white', coat='cloth_teal', legs='cloth_gray', boot='leather', belt='cloth_brown', trim='silver', eye='cloth_blue'), hat='cap', cols_hat='cloth_orange'),
 'child_h': F('child', 'dress', 'braid', dict(skin='skin_hobgoblin', hair='hair_auburn', coat='reed', shirt='fur_cream', legs='cloth_brown', boot='leather', belt='wood_dark', trim='gold', eye='cloth_green')),
}
KIDS['child_g']['cols']['hat'] = 'cloth_orange'

# 1.21.0: the shop's collectors and patrons. There was one of each (the trader, the merchant), so every collector who came in was the same man.
# A collector wears a long coat and a box of cards at the belt; a patron is dressed in rich colors with gold on them.
FINE = {
 'collector_a': F('f', 'coat', 'bob', dict(skin='skin_2', hair='hair_auburn', shirt='fur_cream', coat='cloth_teal', legs='cloth_black', boot='leather', belt='wood_dark', trim='brass', scarf='cloth_yellow', hat='berry', eye='cloth_green'), neck='scarf', hat='beret', glasses='gold', deck=True),
 'collector_b': F('thin', 'coat', 'short', dict(skin='skin_3', hair='hair_gray', shirt='cloth_white', coat='cloth_navy', legs='cloth_gray', boot='cloth_black', belt='bark_dark', trim='silver', scarf='cloth_red', hat='cloth_brown', eye='slate'), neck='collar', hat='cap', glasses='iron', beard='short', old=1, deck=True),
 'collector_c': F('stout_f', 'coat', 'curly', dict(skin='skin_6', hair='hair_brown', shirt='cloth_white', coat='cloth_purple', legs='cloth_black', boot='bark_dark', belt='wood_dark', trim='gold', scarf='cloth_orange', eye='cloth_brown'), neck='scarf', deck=True),
 'collector_d': F('tall', 'coat', 'swept', dict(skin='skin_1', hair='hair_blond', shirt='ice', coat='cloth_green', legs='bark_dark', boot='leather', belt='cloth_brown', trim='brass', scarf='cloth_blue', eye='cloth_blue'), neck='scarf', freckles=True, deck=True),
 'collector_e': F('f', 'coat', 'long', dict(skin='skin_1', hair='hair_ginger', shirt='cloth_white', coat='clay', legs='cloth_navy', boot='wood_dark', belt='cloth_brown', trim='brass', hat='cloth_teal', eye='cloth_green'), neck='collar', hat='beanie', deck=True),
 'collector_f': F('stout', 'coat', 'bald', dict(skin='skin_5', hair='hair_black', shirt='fur_cream', coat='cloth_red', legs='cloth_black', boot='bark_dark', belt='wood_dark', trim='gold', eye='cloth_brown'), neck='collar', beard='full', glasses='gold', deck=True),
 'collector_g': F('a', 'coat', 'crest', dict(skin='skin_hobgoblin', hair='hair_black', shirt='fur_cream', coat='cloth_blue', legs='cloth_brown', boot='leather', belt='bark_dark', trim='brass', scarf='cloth_yellow', eye='gold'), neck='scarf', deck=True),
 'patron_a': F('f', 'dress', 'bun', dict(skin='skin_2', hair='salt', coat='berry', shirt='cloth_white', legs='cloth_purple', boot='cloth_purple', belt='gold', trim='gold', eye='slate'), neck='collar', old=1, glasses='gold'),
 'patron_b': F('tall', 'coat', 'swept', dict(skin='skin_3', hair='hair_gray', shirt='cloth_white', coat='cloth_navy', legs='cloth_black', boot='cloth_black', belt='gold', trim='gold', scarf='berry', eye='cloth_blue'), neck='scarf', beard='moustache', old=1),
 'patron_c': F('stout_f', 'dress', 'long', dict(skin='skin_5', hair='hair_black', coat='cloth_purple', shirt='fur_cream', legs='cloth_purple', boot='bark_dark', belt='gold', trim='gold', hat='cloth_yellow', eye='cloth_brown'), neck='collar', hat='beret'),
 'patron_d': F('stout', 'robe', 'short', dict(skin='skin_4', hair='wood_dark', coat='cloth_teal', trim='gold', boot='bark_dark', legs='cloth_brown', hat='berry', eye='cloth_brown'), hat='cap', beard='full'),
 'patron_e': F('f', 'dress', 'braid', dict(skin='skin_1', hair='hair_blond', coat='cloth_blue', shirt='cloth_white', legs='cloth_navy', boot='cloth_black', belt='gold', trim='gold', eye='cloth_blue'), neck='collar'),
 'patron_f': F('a', 'robe', 'bald', dict(skin='skin_6', hair='salt', coat='cloth_red', trim='gold', boot='cloth_black', legs='cloth_brown', eye='cloth_brown'), beard='short', old=1),
 'patron_g': F('f', 'coat', 'pony', dict(skin='skin_4', hair='hair_auburn', shirt='cloth_white', coat='fur_cream', legs='cloth_brown', boot='leather', belt='gold', trim='gold', scarf='berry', eye='cloth_green'), neck='scarf'),
 # 1.24.0: the eleven at the back table of the Gilded Hand, who play for the travel tools (src/tool_duel.gd). Each is dressed for where they come from.
 'rival_forest': F('f', 'apron', 'braid', dict(skin='skin_1', hair='hair_ginger', shirt='cloth_white', coat='reed', legs='cloth_brown', boot='leather', belt='wood_dark', trim='cloth_white', hat='cloth_green', eye='cloth_green'), hat='headscarf', neck='collar', freckles=True),
 'rival_autumn': F('stout', 'jerkin', 'short', dict(skin='skin_2', hair='hair_brown', shirt='fur_cream', coat='cloth_yellow', legs='cloth_brown', boot='leather', belt='wood_dark', trim='brass', hat='straw', eye='cloth_brown'), hat='veil', beard='moustache'),
 'rival_coast': F('f', 'coat', 'braid', dict(skin='skin_4', hair='hair_gray', shirt='cloth_white', coat='cloth_navy', legs='cloth_gray', boot='cloth_black', belt='cloth_black', trim='gold', hat='cloth_white', eye='slate'), hat='captain', neck='collar', old=1),
 'rival_swamp': F('thin', 'coat', 'long', dict(skin='skin_3', hair='salt', shirt='cloth_gray', coat='cloth_yellow', legs='reed', boot='bark_dark', belt='wood_dark', trim='brass', hat='cloth_yellow', eye='cloth_green'), hat='souwester', beard='full', old=1),
 'rival_fungal': F('f', 'coat', 'buns', dict(skin='skin_6', hair='hair_black', shirt='cloth_white', coat='cloth_purple', legs='cloth_black', boot='bark_dark', belt='wood_dark', trim='silver', eye='cloth_brown'), neck='collar', glasses='gold', mask=True),
 'rival_steppe': F('a', 'vest', 'short', dict(skin='skin_3', hair='hair_auburn', shirt='cloth_red', coat='leather', legs='cloth_navy', boot='bark_dark', belt='wood_dark', trim='brass', hat='cloth_orange', eye='cloth_blue'), hat='beanie', beard='short', rope=True),
 'rival_desert': F('f', 'robe', 'long', dict(skin='skin_5', hair='hair_black', coat='cloth_orange', shirt='fur_cream', trim='gold', boot='leather', legs='cloth_brown', hat='fur_cream', eye='gold'), hat='wrap', goggles='copper'),
 'rival_barrens': F('tall', 'coat', 'swept', dict(skin='skin_1', hair='hair_gray', shirt='cloth_gray', coat='cloth_black', legs='cloth_black', boot='cloth_black', belt='wood_dark', trim='cloth_purple', scarf='cloth_purple', hat='cloth_black', eye='slate'), hat='tophat', neck='scarf', eyes='narrow', beard='chops'),
 'rival_volcanic': F('stout_f', 'apron', 'short', dict(skin='skin_2', hair='hair_blond', shirt='cloth_gray', coat='leather', legs='cloth_black', boot='bark_dark', belt='wood_dark', trim='brass', eye='cloth_blue'), goggles='crystal_blue', patch=True),
 'rival_crystal': F('thin', 'coat', 'afro', dict(skin='skin_1', hair='salt', shirt='cloth_white', coat='cloth_teal', legs='cloth_gray', boot='cloth_black', belt='cloth_black', trim='gold', scarf='cloth_red', eye='cloth_purple'), neck='collar', glasses='iron', beard='moustache', old=1),
 'rival_tundra': F('f', 'coat', 'braid', dict(skin='skin_1', hair='hair_blond', shirt='ice', coat='cloth_brown', legs='cloth_navy', boot='cloth_black', belt='wood_dark', trim='fur_cream', eye='cloth_blue'), neck='fur', eyes='narrow'),
 # 1.25.0: everybody with a name has a look of their own (the smith and the tavern keeper were one man in other clothes). How they are up close: art360_faces.py FACE.
 'keeper_market': F('f', 'coat', 'wavy', dict(skin='skin_3', hair='hair_black', shirt='fur_cream', coat='berry', legs='cloth_purple', boot='leather', belt='wood_dark', trim='gold', scarf='cloth_purple', eye='cloth_green'), neck='scarf', eyes='narrow', named={'streak': 1, 'shawl': 'cloth_purple', 'fringe': 'gold'}),
 'keeper_bakery': F('stout_f', 'apron', 'bun', dict(skin='skin_1', hair='hair_blond', shirt='clay', coat='cloth_white', legs='cloth_brown', boot='leather', belt='cloth_brown', trim='brass', scarf='cloth_red', hat='cloth_white', eye='cloth_blue'), neck='collar', hat='toque'),
 'keeper_apoth': F('f', 'robe', 'lowpony', dict(skin='skin_2', hair='fur_cream', coat='cloth_green', trim='reed', boot='leather', legs='cloth_brown', scarf='cloth_teal', eye='cloth_green'), eyes='sleepy', named={'sash': 'leather'}),
 'keeper_smith': F('stout', 'apron', 'bald', dict(skin='skin_6', hair='hair_gray', shirt='cloth_red', coat='leather', legs='bark_dark', boot='bark_dark', belt='wood_dark', trim='iron', eye='cloth_brown'), beard='full', old=1),
 'keeper_outfit': F('f', 'dress', 'bun', dict(skin='skin_5', hair='hair_black', coat='cloth_pink', shirt='cloth_white', legs='cloth_purple', boot='leather', belt='gold', trim='gold', scarf='cloth_yellow', eye='cloth_brown'), neck='collar', glasses='gold', named={'pins': 'silver'}),
 'keeper_exchange': F('tall', 'coat', 'slick', dict(skin='skin_4', hair='hair_black', shirt='cloth_white', coat='cloth_navy', legs='cloth_black', boot='cloth_black', belt='cloth_black', trim='gold', scarf='cloth_teal', eye='gold'), neck='scarf', beard='goatee', eyes='narrow'),
 'keeper_tavern': F('stout', 'vest', 'receding', dict(skin='skin_3', hair='salt', shirt='cloth_white', coat='cloth_green', legs='cloth_brown', boot='leather', belt='wood_dark', trim='brass', eye='cloth_blue'), beard='chops', old=1),
 'keeper_guild': F('f', 'coat', 'undercut', dict(skin='skin_4', hair='hair_auburn', shirt='cloth_gray', coat='cloth_blue', legs='cloth_navy', boot='bark_dark', belt='leather', trim='gold', scarf='cloth_red', eye='cloth_brown'), neck='scarf', named={'plate': 1}),
 'keeper_rival': F('tall', 'coat', 'long', dict(skin='skin_1', hair='hair_black', shirt='cloth_gray', coat='cloth_purple', legs='cloth_black', boot='cloth_black', belt='cloth_black', trim='silver', scarf='cloth_gray', eye='cloth_purple'), neck='collar', beard='goatee', eyes='narrow', named={'streak': 1}),
 'keeper_stable': F('a', 'vest', 'messy', dict(skin='skin_1', hair='hair_ginger', shirt='fur_cream', coat='cloth_green', legs='cloth_brown', boot='leather', belt='wood_dark', trim='brass', scarf='cloth_orange', eye='cloth_green'), neck='scarf', freckles=True, named={'sash': 'leather'}),
 'keeper_arena': F('tall', 'coat', 'sidepart', dict(skin='skin_2', hair='hair_gray', shirt='cloth_white', coat='cloth_red', legs='cloth_black', boot='cloth_black', belt='gold', trim='gold', scarf='cloth_white', eye='cloth_blue'), neck='collar', beard='short', old=1, named={'epaulettes': 1, 'medal': 1}),
 'keeper_hall': F('thin', 'coat', 'receding', dict(skin='skin_5', hair='salt', shirt='cloth_white', coat='cloth_teal', legs='cloth_gray', boot='cloth_black', belt='cloth_black', trim='gold', scarf='cloth_yellow', eye='cloth_brown'), neck='collar', glasses='iron', old=1),
 'player_jory': F('thin', 'apron', 'messy', dict(skin='skin_2', hair='hair_brown', shirt='cloth_yellow', coat='cloth_white', legs='cloth_brown', boot='leather', belt='wood_dark', trim='brass', eye='cloth_brown'), freckles=True),
 'player_petra': F('f', 'vest', 'bob', dict(skin='skin_3', hair='hair_black', shirt='reed', coat='bark_dark', legs='cloth_brown', boot='bark_dark', belt='wood_dark', trim='brass', hat='cloth_green', eye='cloth_green'), hat='hood', eyes='narrow', freckles=True),
 'player_wyn': F('stout', 'apron', 'short', dict(skin='skin_2', hair='hair_auburn', shirt='cloth_blue', coat='cloth_brown', legs='cloth_brown', boot='leather', belt='wood_dark', trim='brass', scarf='cloth_red', hat='straw', eye='cloth_blue'), hat='straw'),
 'player_tamsin': F('f', 'dress', 'pigtails', dict(skin='skin_1', hair='hair_ginger', coat='cloth_yellow', shirt='cloth_white', legs='cloth_green', boot='leather', belt='cloth_green', trim='cloth_green', eye='cloth_green'), freckles=True, named={'flower': 1}),
 'player_garrick': F('stout', 'tunic', 'buzz', dict(skin='skin_4', hair='hair_black', coat='cloth_white', legs='cloth_navy', boot='cloth_black', belt='wood_dark', trim='cloth_navy', hat='cloth_navy', eye='slate'), hat='beanie', beard='stubble', named={'stripes': 'cloth_navy'}),
 'player_brenna': F('stout_f', 'robe', 'bob', dict(skin='skin_2', hair='hair_brown', coat='cloth_brown', trim='reed', boot='bark_dark', legs='cloth_brown', hat='reed', eye='cloth_green'), hat='headscarf', eyes='sleepy'),
 'player_fenn': F('thin', 'coat', 'shaggy', dict(skin='skin_1', hair='fur_cream', shirt='cloth_gray', coat='cloth_teal', legs='cloth_brown', boot='bark_dark', belt='wood_dark', trim='brass', scarf='cloth_orange', hat='berry', eye='cloth_teal'), hat='mushroom', neck='scarf', eyes='sleepy', beard='goatee'),
 'player_hale': F('a', 'vest', 'lowpony', dict(skin='skin_hobgoblin', hair='hair_brown', shirt='cloth_white', coat='leather', legs='cloth_navy', boot='bark_dark', belt='wood_dark', trim='brass', scarf='cloth_red', hat='leather', eye='cloth_brown'), hat='drover', neck='scarf', beard='moustache', eyes='narrow', named={'feather': 'fur_fox'}),
 'player_isolde': F('f', 'robe', 'bald', dict(skin='skin_1', hair='hair_gray', coat='ice', trim='cloth_white', boot='cloth_gray', legs='cloth_gray', hat='ice', eye='cloth_blue'), hat='habit', eyes='narrow'),
 'player_dunstan': F('tall', 'robe', 'short', dict(skin='skin_4', hair='hair_black', coat='cloth_orange', trim='gold', boot='leather', legs='cloth_brown', hat='sand', eye='cloth_brown'), hat='wrap', beard='short', eyes='narrow'),
 'player_rurik': F('stout', 'jerkin', 'topknot', dict(skin='skin_2', hair='hair_ginger', shirt='cloth_gray', coat='cloth_black', legs='bark_dark', boot='bark_dark', belt='iron', trim='fur_cream', eye='gold'), beard='full', neck='fur'),
 'player_maeve': F('f', 'robe', 'long', dict(skin='skin_5', hair='hair_gray', coat='cloth_purple', trim='bark_dark', boot='bark_dark', legs='cloth_black', scarf='cloth_black', eye='slate'), eyes='narrow', old=1, named={'shawl': 'cloth_black', 'pins': 'fur_cream'}),
 'player_corwin': F('tall', 'coat', 'slick', dict(skin='skin_1', hair='hair_gray', shirt='cloth_purple', coat='cloth_black', legs='cloth_black', boot='cloth_black', belt='cloth_black', trim='silver', scarf='cloth_purple', eye='cloth_purple'), neck='scarf', glasses='iron'),
 'player_gilded': F('a', 'coat', 'long', dict(skin='skin_3', hair='hair_black', shirt='cloth_black', coat='cloth_red', legs='cloth_black', boot='cloth_black', belt='gold', trim='gold', scarf='cloth_black', hat='cloth_black', eye='gold'), hat='drover', neck='scarf', beard='goatee', named={'halfmask': 'gold', 'feather': 'petal_red'}),
 'master_ashgrove': F('f', 'dress', 'bun', dict(skin='skin_1', hair='salt', coat='cloth_green', shirt='cloth_white', legs='cloth_green', boot='cloth_black', belt='gold', trim='gold', scarf='reed', hat='gold', eye='cloth_green'), neck='fur', hat='circlet'),
 'master_corvane': F('a', 'robe', 'locs', dict(skin='skin_5', hair='hair_black', coat='cloth_yellow', trim='cloth_orange', boot='leather', legs='cloth_brown', scarf='cloth_orange', eye='gold'), beard='goatee'),
 'master_maelis': F('f', 'coat', 'afro', dict(skin='skin_6', hair='hair_black', shirt='cloth_purple', coat='cloth_white', legs='cloth_purple', boot='cloth_black', belt='gold', trim='gold', scarf='cloth_purple', hat='gold', eye='cloth_brown'), hat='circlet', neck='collar', named={'epaulettes': 1, 'medal': 1}),
 'wren': F('f', 'apron', 'bun', dict(skin='skin_3', hair='hair_gray', shirt='ice', coat='cloth_navy', legs='cloth_brown', boot='leather', belt='wood_dark', trim='brass', scarf='cloth_red', eye='cloth_brown'), neck='collar', old=1, glasses='gold', named={'pins': 'petal_yellow'}),      # who ran the press for your grandmother: she was the trader in other colors
}
WOMEN = ('f', 'stout_f')
def is_woman(name, o): return o['build'] in WOMEN or (o['build'] == 'child' and (o['outfit'] == 'dress' or o['hair'] in ('twin', 'braid', 'pony')))


def folk(names=None):
    crowd(); bad = 0; out = []
    people = dict(PEOPLE); people.update(KIDS); people.update(FINE)
    for name, o in people.items():
        if names and name not in names: continue
        sh = sheet(o); save(sh, name); bad += check_frames(name, sh); out.append(name)
    print('townsfolk written:', len(out), 'sheets; frames with a fault:', bad)
    # data/people.json: for each sheet, the ramps of what a crowd may swap, so the game can dress the same person in other colours
    pj = {'sheets': {}, 'families': CLOTH_FAMILIES, 'ramps': {}, 'women': [n for n, o in people.items() if is_woman(n, o)]}      # 1.21.0: whose name should be a woman's
    for name, o in people.items():
        sw = {}
        for mat in SWAPPABLE:
            rr = o['cols'].get(mat)
            if rr and family(rr) and (mat != 'hat' or o.get('hat')) and (mat != 'scarf' or o.get('neck') == 'scarf') and (mat != 'shirt' or o.get('outfit') != 'robe'):
                if rr in sw.values(): continue                       # two parts in one ramp swap together
                if rr in (o['cols'].get('skin'), o['cols'].get('hair')): continue
                sw[mat] = rr
        pj['sheets'][name] = sw
    for fam in CLOTH_FAMILIES.values():
        for rr in fam: pj['ramps'][rr] = [rgbhex(c) for c in PAL.ramp(rr)]
    json.dump(pj, open(P('data/people.json'), 'w'), indent=1)


def check_frames(name, sh):
    """A frame cut off by its edge, or with a piece floating free of the figure, is a fault."""
    from scipy import ndimage
    a = np.array(sh)[..., 3] > 0; bad = 0
    for r in range(3):
        for f in range(17):
            fr = a[r * H:r * H + H, f * W:f * W + W]
            if fr[0].any() or fr[:, 0].any() or fr[:, -1].any(): bad += 1; print('  cut off by its frame:', name, VIEWS[r], f)
            if ndimage.label(fr, structure=np.ones((3, 3)))[1] != 1: bad += 1; print('  floating piece:', name, VIEWS[r], f)
    return bad


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if what in ('all', 'data'): data()
    if what in ('all', 'hero'): hero()
    if what == 'more': hero(sys.argv[2:])
    if what in ('all', 'folk'): folk()
    if what == 'one': folk(sys.argv[2:])
