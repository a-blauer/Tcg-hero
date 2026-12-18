# 0.92.0: contact sheets and checks for the people (art92_people.py): the hero laid up from its layers exactly as src/looks.gd does it and
# coloured to a look, in every view and pose, with a sample of looks, every grade of armor and every weapon; every townsperson and child.
# Writes PREVIEW/people_*.png and PREVIEW/people_checks.txt.   python3 art92_people_check.py [base project for before | after]
import sys, json
from art92_people_draw import *
PREVIEW = os.environ.get('PREVIEW', '/tmp/people_sheets'); os.makedirs(PREVIEW, exist_ok=True)      # 0.92.0 (round 2): its own folder unless told, never a shared one

HUM = json.load(open(P('data/humans.json')))
ACT = P('assets/actors')
def L(name): return Image.open(os.path.join(ACT, name + '.png')).convert('RGBA')


def fix(look):
    out = {'build': 'a', 'outfit': 'vest', 'hat': 'none', 'hair': 'pony', 'beard': 'none'}
    out.update({k: v for k, v in HUM['default'].items()})
    out['hair_col'] = out.pop('hair'); out['hat_col'] = out.pop('hat')
    out.update({'hair': 'pony', 'hat': 'none'})
    out.update(look); return out


SLOTS = {"skin": "skin", "hair_col": "hair", "eye": "eye", "shirt": "shirt", "coat": "coat", "legs": "legs", "boot": "boot", "scarf": "scarf", "belt": "belt", "trim": "trim", "hat_col": "hat"}


def layers(lk, worn=(0, 0, 0), arms=False):
    bf = 'f' if lk.get('build') == 'b' else ''
    of = lk.get('outfit', 'vest'); t0 = worn[0]
    out = ['hero_body%s_%d%s' % (bf, t0, ('_' + of) if (t0 == 0 and of != 'vest') else '')]
    hat_on = worn[1] == 0 and lk.get('hat', 'none') != 'none'
    if lk['hair'] != 'bald':
        under = worn[1] in (1, 2, 3, 5) or (hat_on and lk['hat'] != 'bandana')
        out.append('hero_hair_%s%s' % (lk['hair'], '_low' if under else ''))
    if lk.get('beard', 'none') != 'none': out.append('hero_beard_' + lk['beard'])
    if worn[2] > 0: out.append('hero_boots%s_%d' % (bf, worn[2]))
    if worn[1] > 0: out.append('hero_helm_%d' % worn[1])
    elif hat_on: out.append('hero_hat_' + lk['hat'])
    if arms: out.append('hero_arms%s%s' % (bf, '_coat' if (t0 == 0 and of != 'vest') else ''))
    return out


def recolor(img, lk):
    a = np.array(img); flat = a.reshape(-1, 4); m = {}
    for slot, key in SLOTS.items():
        want = lk.get(slot)
        if want is None: continue
        src = HUM['keys'][key]; dst = HUM['tones'].get(want, src)
        for c0, c1 in zip(src, dst): m.setdefault(tuple(hexrgb(c0)), hexrgb(c1))
    for i in range(len(flat)):
        if flat[i, 3] and tuple(flat[i, :3]) in m: flat[i, :3] = m[tuple(flat[i, :3])]
    return Image.fromarray(a, 'RGBA')


def hero_img(look, worn=(0, 0, 0), arms=True):
    lk = fix(look); im = None
    for n in layers(lk, worn, arms):
        li = L(n)
        if im is None: im = li.copy()
        else: im.alpha_composite(li)
    return recolor(im, lk)


def cell(sheet_img, view, frame): return sheet_img.crop((frame * W, view * H, frame * W + W, view * H + H))


LOOKS = [
    ('first hero', {}),
    ('fem dress', {'build': 'b', 'outfit': 'dress', 'hair': 'long', 'skin': 'skin_4', 'hair_col': 'hair_black', 'coat': 'cloth_purple', 'shirt': 'cloth_white'}),
    ('coat cap', {'outfit': 'coat', 'hat': 'cap', 'hair': 'short', 'beard': 'short', 'skin': 'skin_6', 'hair_col': 'hair_gray', 'coat': 'cloth_navy', 'hat_col': 'cloth_red', 'legs': 'cloth_brown'}),
    ('tunic straw', {'outfit': 'tunic', 'hat': 'straw', 'hair': 'curly', 'skin': 'skin_3', 'hair_col': 'hair_blond', 'coat': 'cloth_green', 'hat_col': 'fur_cream'}),
    ('fem bun', {'build': 'b', 'hair': 'bun', 'skin': 'skin_1', 'hair_col': 'hair_ginger', 'coat': 'cloth_teal', 'scarf': 'cloth_yellow'}),
    ('hood', {'hat': 'hood', 'hair': 'long', 'hat_col': 'cloth_black', 'skin': 'skin_5', 'beard': 'full', 'hair_col': 'wood_dark'}),
    ('twin', {'build': 'b', 'outfit': 'tunic', 'hair': 'twin', 'hair_col': 'cloth_pink', 'skin': 'skin_2', 'coat': 'cloth_blue'}),
    ('bandana', {'hat': 'bandana', 'hair': 'messy', 'hat_col': 'cloth_red', 'skin': 'skin_goblin', 'hair_col': 'hair_black'}),
]

if __name__ == "__main__" and "reports" not in sys.argv and "compare" not in sys.argv:
    bg = PAL.col('grass_meadow', 4); items = []
    frames = [(0, 0), (0, 2), (0, 4), (1, 0), (1, 3), (2, 0), (2, 5), (0, 10), (0, 9), (1, 12)]
    for name, lk in LOOKS:
        im = hero_img(lk)
        for (v, f) in frames: items.append(('%s %s%d' % (name, 'sfb'[v], f), cell(im, v, f)))
    sheet(items, os.path.join(PREVIEW, 'people_looks.png'), scale=3, cols=len(frames), bg=bg, title='The hero, laid up from layers and coloured to eight looks (side, front, back; walk, strike, hurt, guard)')
    items = []
    for t in range(0, 7):
        for b in ('a', 'b'):
            im = hero_img({'build': b, 'hair': 'short' if b == 'a' else 'long'}, (t, t, t))
            for (v, f) in ((0, 0), (1, 0), (2, 0), (0, 3)): items.append(('grade %d %s %s' % (t, b, 'sfb'[v]), cell(im, v, f)))
    sheet(items, os.path.join(PREVIEW, 'people_grades.png'), scale=3, cols=8, bg=bg, title='Every grade of armor, helm and boots, both builds')
    print('sheets in', PREVIEW)


def reports():
    """report() on every frame of every townsperson and child sheet, the hero laid up in the sample looks and every grade, every drawn angle
    of every weapon and tool, and every portrait. Writes PREVIEW/people_checks.txt."""
    import glob
    lines = []; tot = {}
    def add(group, img, name, kind='sprite', parts=1):
        r = report(img, PAL, kind, name, parts=parts); g = tot.setdefault(group, [0, 0, []]); g[0] += 1; g[1] += r['pass']
        if not r['pass']: g[2].append(report_line(r))
        return r
    folk_names = sorted(os.path.basename(f)[:-4] for f in glob.glob(os.path.join(ACT, 'villager_*.png')) + glob.glob(os.path.join(ACT, 'child_*.png'))) + ['merchant', 'trader']
    for n in folk_names:
        im = L(n)
        for v in range(3):
            for f in range(17): add('townsfolk and children (every frame)', cell(im, v, f), '%s %s%d' % (n, 'sfb'[v], f))
    for name, lk in LOOKS:
        im = hero_img(lk)
        for v in range(3):
            for f in range(17): add('the hero laid up, 8 looks (every frame)', cell(im, v, f), '%s %s%d' % (name, 'sfb'[v], f))
    for t in range(1, 7):
        for b in ('a', 'b'):
            im = hero_img({'build': b}, (t, t, t))
            for v in range(3):
                for f in range(17): add('the hero in each armor grade, both builds (every frame)', cell(im, v, f), 'grade%d%s %s%d' % (t, b, 'sfb'[v], f))
    for f in sorted(glob.glob(os.path.join(ACT, 'wr_*.png'))):
        im = Image.open(f).convert('RGBA'); S = im.height
        for i in range(im.width // S): add('weapons and tools, every drawn angle', im.crop((i * S, 0, i * S + S, S)), '%s a%d' % (os.path.basename(f)[:-4], i), 'small')
    for n in ['w_shield', 'w_bolt', 'w_sword', 'w_greatsword', 'w_dagger', 'w_crossbow', 'w_axe', 'w_pick']:
        add('single pictures of held things', L(n), n, 'small')
    for f in sorted(glob.glob(P('assets/portraits/*.png'))):
        add('portraits (64 and 32 px)', Image.open(f).convert('RGBA'), os.path.basename(f)[:-4], 'sprite' if '_s' not in os.path.basename(f) else 'small')
    for g, (n, ok, bad) in tot.items():
        lines.append('%-58s %5d checked  %5d pass' % (g, n, ok))
        lines += ['    ' + b for b in bad[:12]]
        if len(bad) > 12: lines.append('    ... and %d more' % (len(bad) - 12))
    open(os.path.join(PREVIEW, 'people_checks.txt'), 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))


if __name__ == '__main__' and 'reports' in sys.argv: reports()


def compare(base, out):
    """Before | after sheets at 4x (portraits 3x) of the people's own pictures, from an untouched copy of the game (base) and this one."""
    sys.path.insert(0, '/home/claude/ag/art'); from compare_pilot import pairs_sheet
    def A(root, n): return Image.open(os.path.join(root, 'assets/actors/%s.png' % n)).convert('RGBA')
    def fr(img, v, f, h=40): return img.crop((f * 32, v * h, f * 32 + 32, v * h + h))
    old_h = A(base, 'hero_full'); new_h = A(PROJ, 'hero_full')
    items = [(lab, fr(old_h, v, f), fr(new_h, v, f)) for v, f, lab in ((0, 0, 'side idle'), (0, 3, 'side walk'), (0, 10, 'side strike'), (0, 9, 'side hurt'), (1, 0, 'front idle'), (1, 3, 'front walk'), (2, 0, 'back idle'), (2, 5, 'back walk'), (0, 8, 'dash'))]
    print(pairs_sheet(items, 4, 5, 'The hero (first look), 4x: before (0.91) | after (0.92)', os.path.join(out, 'cmp_people_hero_4x.png')))
    names = ['merchant', 'trader'] + ['villager_%s' % c for c in 'abcdefghijkl'] + ['villager_m05', 'villager_m12', 'villager_m23', 'villager_m40']
    items = [(n, fr(A(base, n), 1, 0), fr(A(PROJ, n), 1, 0)) for n in names]
    print(pairs_sheet(items, 4, 6, 'Townsfolk facing you, 4x: before (0.91) | after (0.92)', os.path.join(out, 'cmp_people_folk_4x.png')))
    items = [(n, Image.open(os.path.join(base, 'assets/actors/%s.png' % n)).convert('RGBA'), Image.open(os.path.join(PROJ, 'assets/actors/%s.png' % n)).convert('RGBA')) for n in ('w_sword', 'w_greatsword', 'w_dagger', 'w_crossbow', 'w_axe', 'w_pick', 'w_shield', 'w_bolt')]
    print(pairs_sheet(items, 4, 4, 'What the hero holds, 4x: before (0.91, one picture, turned in the game) | after (0.92, grade 1 of 32 drawn angles)', os.path.join(out, 'cmp_people_held_4x.png')))
    items = [(n, Image.open(os.path.join(base, 'assets/portraits/%s.png' % n)).convert('RGBA'), Image.open(os.path.join(PROJ, 'assets/portraits/%s.png' % n)).convert('RGBA')) for n in ['merchant', 'trader'] + ['villager_%s' % c for c in 'abcdefghijkl']]
    print(pairs_sheet(items, 2, 4, 'Portraits, 64 px at 2x: before (0.91) | after (0.92)', os.path.join(out, 'cmp_people_portraits_2x.png')))


if __name__ == '__main__' and 'compare' in sys.argv: compare(sys.argv[2], sys.argv[3])
