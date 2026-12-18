# 0.92.0 (uiart): every icon of the game, redrawn as one family: 16 px icons in assets/ui/icons.png (each in the cell it always had,
# so data/icons.json keeps every key and place), the forty abilities as new cells "sk_<ability>" in rows 18-21 of the same atlas, and a
# 24 px set in assets/ui/icons24.png (data/icons24.json) for the places that show an item larger (the Bag's slots, gear and weapon
# lists), drawn at that size instead of being enlarged. Re-runnable: it paints only these files and adds only its own keys.
#   python3 art_src/art92_uiart_icons.py            (writes the atlases and the before | after sheets in UIART_SHEETS)
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from art92_uiart_common import *
from art92_uiart_icons16a import I16A
from art92_uiart_icons16b import I16B
from art92_uiart_icons16c import I16C
from art92_uiart_icons16d import I16D
from art92_uiart_icons16e import I16E
from art92_uiart_icons16f import I16F
from art92_uiart_skills import SK

BASE = os.environ.get('UIART_BASE', '/home/claude/ag/base93/tcg-tamer')      # the untouched art, for the before | after sheets only
SKILL_ORDER = ["rush", "slam", "hook", "cry", "edge", "poise", "thirst", "finish", "firebolt", "nova", "spark", "starfall", "focus", "flow", "potency",
               "spellblade", "step", "knives", "smoke", "mark", "venom", "precision", "ambush", "quick", "wolf", "vines", "totem", "stampede", "pack", "tap",
               "swift", "kin", "mend", "ward", "blink", "thorns", "vigor", "fleet", "tonic", "laststand"]
# Icons that are several parts on purpose (a paw print, a bunch of berries, a crossbow's string): how many parts each may have.
PARTS = {'paw': 5, 'dust': 2, 'venom': 2, 'blink': 6, 'flow': 3, 'vines': 3, 'spark': 2, 'starfall': 2, 'rush': 4, 'slam': 3, 'cry': 3, 'thirst': 3, 'potency': 3,
         'precision': 5, 'mark': 3, 'quick': 5, 'swift': 2, 'kin': 2, 'pack': 3, 'tap': 5, 'ward': 1, 'thorns': 9, 'fleet': 2, 'nova': 9, 'knives': 4,
         'finish': 2, 'step': 2, 'el_frost': 1, 'tether': 1, 'w_dagger_1': 2, 'w_dagger_2': 2, 'w_dagger_3': 2, 'w_dagger_4': 2, 'w_dagger_5': 2,
         'w_dagger_6': 2, 'g_head_6': 3, 'booster': 1, 'sword': 1, 'potion': 1, 'ink': 1, 'stampede': 1}


def all16():
    d = {}
    for part in (I16A, I16B, I16C, I16D, I16E, I16F): d.update(part)
    return d


def render(entry, size=16):
    rows_, ramps = entry[0], entry[1]; fx = entry[2] if len(entry) > 2 else None
    return icon(rows_, ramps, size=size, fixed=fx)


def build():
    ip = P('data/icons.json'); icons = json.load(open(ip))
    d16 = all16(); made = {}; lines = []; fails = 0
    icons = {k: v for k, v in icons.items() if not k.startswith('sk_')}      # the abilities' cells are laid out again below (re-runnable)
    for k in icons:
        if k not in d16: raise SystemExit('no 16 px drawing for icon %s' % k)
    rows_n = 18 + (len(SKILL_ORDER) + 9) // 10
    atlas = Image.new('RGBA', (160, rows_n * 16), (0, 0, 0, 0))
    for k, (x, y) in icons.items():
        im = render(d16[k]); atlas.alpha_composite(im, (x, y)); made[k] = im
    for i, sid in enumerate(SKILL_ORDER):                       # the abilities: new cells, keys added to icons.json
        x, y = (i % 10) * 16, (18 + i // 10) * 16; im = render(SK[sid]); atlas.alpha_composite(im, (x, y)); made['sk_' + sid] = im
        icons['sk_' + sid] = [x, y]
    for k, im in made.items():
        r = check(k, im, 'small', PARTS.get(k[3:] if k.startswith('sk_') else k, 1)); lines.append(report_line(r)); fails += not r['pass']
    atlas.save(P('assets/ui/icons.png'))
    txt = json.dumps(icons, separators=(', ', ': '))                 # the file's own layout: one line, ", " and ": "
    open(ip, 'w').write(txt)
    return made, lines, fails


def sheets(made):
    base_png = os.path.join(BASE, 'assets/ui/icons.png'); base_json = os.path.join(BASE, 'data/icons.json')
    old = {}
    if os.path.exists(base_png):
        bi = Image.open(base_png).convert('RGBA'); bj = json.load(open(base_json))
        for k, (x, y) in bj.items(): old[k] = bi.crop((x, y, x + 16, y + 16))
    keys = [k for k in made if not k.startswith('sk_')]
    pairs = [(k, old.get(k), made[k]) for k in keys]
    for i in range(0, len(pairs), 60):
        before_after(pairs[i:i + 60], os.path.join(OUT_SHEETS, 'icons16_before_after_%d.png' % (i // 60 + 1)), scale=4, cols=6)
    names_sheet([(k, made[k]) for k in keys], os.path.join(OUT_SHEETS, 'icons16_all.png'), scale=4, cols=12)
    names_sheet([(k, made[k]) for k in made if k.startswith('sk_')], os.path.join(OUT_SHEETS, 'skills16_all.png'), scale=4, cols=10, bg=(52, 40, 30))


if __name__ == '__main__':
    made, lines, fails = build()
    for l in lines: print(l)
    print('icons16: %d drawn, %d failing a check' % (len(made), fails))
    sheets(made)
    try:
        import art92_uiart_icons24 as i24
        i24.main()
    except ImportError as e:
        print('no 24 px set yet:', e)
