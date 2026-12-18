# 0.92.0 (cards2): installs region 2's card pictures and field models (the Tidelands: Saltwind Coast, Mirefen, Sporehollow; the six
# cave species; the Tide Mother, Old Snapjaw, the Elder Morel boss and the Broodmother), the files of CARD_SPEC.md sections 1 and 2:
#   assets/card_art/<id>.png          5 rows (one per form): 124 x 100 three times, 134 x 104, 134 x 224 (Mythic full art); 134 x 628
#   data/card_art.json                {"<id>": {"focus": [[x, y] per row], "credit": ""}}  (only these ids' keys are written)
#   assets/creatures_field/<id>.png   5 rows x 6 frames of 80 x 64 (idle A, idle B, wind-up, strike, hurt, felled), facing right
#   data/field.json                   {"<id>": {"box": [x, y, w, h], "eye": [x, y], "hit": [x, y]}}  (only these ids' keys)
# Pictures: art92_cards2_coast.py, _swamp.py, _fungal.py, _cave.py, _bosses.py (one function per species; kit and scenery in _kit.py,
# _scene.py, _zones.py). Field models: art92_cards2_field.py (the creature helpers' rigs, drawn again at about twice the size).
# Re-runnable on a merged tree: it writes only these files and keys, and only when their bytes change.
# Checks and sheets go to PREVIEW_CARDS2 (default /tmp/peek_cards2/sheets).
# Run from art_src:  python3 art92_cards2.py [ids...] [--no-field] [--no-pics] [--no-preview]
import json, os, sys, io
import numpy as np
from PIL import Image, ImageDraw
from art92_cards2_kit import *            # noqa: F401,F403
import art92_cards2_field as FIELD

SPECIES = ['tide_crab', 'salt_gull', 'shore_seal', 'reef_jelly', 'tidepool_snail', 'surf_otter', 'sea_serpent', 'harbor_pelican',
           'bog_toad', 'mire_slime', 'reed_heron', 'marsh_snapper', 'mud_eel', 'lantern_jelly', 'bloom_shambler', 'fen_croc',
           'glow_capling', 'spore_slime', 'mycelid', 'puff_moth', 'rot_toad', 'stalker_spider', 'shelf_tortoise', 'elder_morel',
           'cave_bat', 'ore_crawler', 'blind_newt', 'stalag_crab', 'gloom_slime', 'tunnel_worm',
           'boss_coast', 'boss_swamp', 'boss_fungal', 'boss_broodmother']
BASE = os.environ.get('BASE_CARDS2', '/home/claude/ag/base96/tcg-tamer')
MODULES = ('art92_cards2_coast', 'art92_cards2_swamp', 'art92_cards2_fungal', 'art92_cards2_cave', 'art92_cards2_bosses')


def pictures():
    """id -> (function, forms) from every picture module."""
    out = {}
    for mod in MODULES:
        try: M = __import__(mod)
        except ImportError as ex:
            if mod in str(ex): continue
            raise
        out.update(M.PICS)
    return out


def save_keyed(rel, entries):
    """Add or change only these keys of a dict-shaped data file, keeping every other key and the file's layout (indent 1, keys in
    the order they were first written)."""
    path = P(rel); d = json.load(open(path)) if os.path.exists(path) else {}
    for k, v in entries.items(): d[k] = v
    txt = json.dumps(d, indent=1) + '\n'
    if not os.path.exists(path) or open(path).read() != txt: open(path, 'w').write(txt)


def save_png(img, path):
    """Write a PNG only when its pixels changed (a re-run leaves the file, and Godot's import of it, alone)."""
    if os.path.exists(path):
        old = Image.open(path).convert('RGBA')
        if old.size == img.size and np.array_equal(np.array(old), np.array(img)): return False
    img.save(path, optimize=False); return True


def build_pic(sid, fn, forms):
    tall = []; foci = []
    for i, f in enumerate(forms):
        im, foc = fn(i, f)[:2]
        assert im.size == (W, H), (sid, im.size)
        tall.append(im); foci.append(foc)
    sh = crop_rows(tall)
    focus = []
    for r in range(5):
        x0, y0, x1, y1 = WIN[r]; fx, fy = foci[r]
        focus.append([int(min(x1 - x0 - 1, max(0, round(fx - x0)))), int(min(y1 - y0 - 1, max(0, round(fy + OY - y0))))])
    return sh, tall, focus


def check_pic(sid, sh):
    """Sizes, rows filled (no transparency inside a row, none outside), palette only, no dither."""
    a = np.array(sh); bad = []
    if sh.size != (134, 628): bad.append('size %s' % (sh.size,))
    for r, (w, h) in enumerate(ROW_SIZE):
        y0 = ROW_Y[r]; blk = a[y0:y0 + h, :w]
        if (blk[..., 3] != 255).any(): bad.append('row %d has transparent pixels' % r)
        if w < 134 and (a[y0:y0 + h, w:, 3] != 0).any(): bad.append('row %d spills past its width' % r)
        rr = report(Image.fromarray(blk), PAL, 'tile', '%s_r%d' % (sid, r))
        if rr['palette'] < 1.0: bad.append('row %d palette %.4f' % (r, rr['palette']))
        if rr['checker'] > 0.01: bad.append('row %d checker %.4f' % (r, rr['checker']))
    return bad


def old_card(sid, v):
    """The old picture of a form as the game staged it, approximated for the before | after sheet: the base copy's cards_x close-up of
    that form on its own, cut to the 124 x 100 window round its eye."""
    p_ = os.path.join(BASE, 'assets/cards_x/%s.png' % sid)
    cr = json.load(open(os.path.join(BASE, 'data/creatures.json')))
    e = next(s for s in cr if s['id'] == sid); ax = e['art']['x']; w, h = ax['w'], ax['h']
    im = Image.open(p_).convert('RGBA').crop((0, v * h, w, v * h + h)); ex, ey = ax['e'][v]
    bg = Image.open(os.path.join(BASE, 'assets/cards/bg_%s.png' % e.get('biome', 'coast'))).convert('RGBA') if os.path.exists(os.path.join(BASE, 'assets/cards/bg_%s.png' % e.get('biome', 'coast'))) else None
    win = Image.new('RGBA', (124, 100), (62, 70, 84, 255))
    if bg is not None: win.alpha_composite(bg.resize((124, 100), Image.NEAREST))
    win.alpha_composite(im, (int(62 - ex), int(46 - ey)))
    return win


def main(argv):
    ids = [a for a in argv if not a.startswith('--')] or SPECIES
    do_field = '--no-field' not in argv; do_pics = '--no-pics' not in argv; prev = '--no-preview' not in argv
    os.makedirs(P('assets/card_art'), exist_ok=True); os.makedirs(P('assets/creatures_field'), exist_ok=True)
    pics = pictures() if do_pics else {}; arts = {}; fields = {}; lines = []
    for sid in ids:
        if do_pics and sid in pics:
            fn, forms = pics[sid]
            sh, tall, focus = build_pic(sid, fn, forms)
            bad = check_pic(sid, sh)
            save_png(sh, P('assets/card_art/%s.png' % sid)); arts[sid] = {'focus': focus, 'credit': ''}
            lines.append('%-18s picture 134x628  %s' % (sid, 'PASS' if not bad else 'FAIL ' + '; '.join(bad)))
            if prev: preview_pic(sid, sh, forms)
        elif do_pics:
            lines.append('%-18s picture: not drawn yet' % sid)
        if do_field and sid in FIELD.FIELD:
            fsh, cells, ent, k = FIELD.build(sid)
            save_png(fsh, P('assets/creatures_field/%s.png' % sid)); fields[sid] = ent
            reps = [report(c, PAL, 'small' if (np.array(c)[..., 3] > 0).sum() <= 400 else 'sprite', '%s_r%d_f%d' % (sid, r, i), parts=None if i == 5 else 1)
                    for r, rc in enumerate(cells) for i, c in enumerate(rc)]
            npass = sum(r_['pass'] for r_ in reps)
            lines.append('%-18s field 480x320  k %.2f  box %s  frames pass %d/%d' % (sid, k, ent['box'], npass, len(reps)))
            for r_ in reps:
                if not r_['pass']: lines.append('    ' + report_line(r_))
    if arts: save_keyed('data/card_art.json', arts)
    if fields: save_keyed('data/field.json', fields)
    tag = '_'.join(ids) if len(ids) < 4 else 'all'
    open(os.path.join(PREV, 'checks_cards2_%s.txt' % tag[:60]), 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


def preview_pic(sid, sh, forms):
    """The five rows side by side at 2x, and the Common row at 4x (to judge the pixels)."""
    cw = 124 * 3 + 134 * 2 + 4 * 6
    out = Image.new('RGBA', (cw, 224 + 8), (36, 34, 42, 255)); x = 4
    for v in range(5):
        w, h = ROW_SIZE[v]; out.alpha_composite(sh.crop((0, ROW_Y[v], w, ROW_Y[v] + h)), (x, 4)); x += w + 6
    out.resize((out.width * 2, out.height * 2), Image.NEAREST).save(os.path.join(PREV, 'pic_%s.png' % sid))
    r0 = sh.crop((0, 0, 124, 100)); r0.resize((496, 400), Image.NEAREST).save(os.path.join(PREV, 'pic_%s_r0_4x.png' % sid))


if __name__ == '__main__':
    main(sys.argv[1:])
