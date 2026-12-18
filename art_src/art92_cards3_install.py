# 0.92.0 (cards3): writes the Drylands' card pictures and field models into the game (CARD_SPEC.md 1 and 2) and makes the sheets.
#   python3 art92_cards3_install.py            all 27 species of region 3 (24 creatures and the 3 bosses)
#   python3 art92_cards3_install.py id id ...  only these
#   ... --cards / --field                      only the pictures / only the field models
# Re-runnable on a merged tree: it writes only assets/card_art/<id>.png and assets/creatures_field/<id>.png of these ids, and only their
# keys in data/card_art.json and data/field.json (one key per line, sorted; every other key kept).
import os, sys, json, time, importlib
import numpy as np
from PIL import Image
from art92_cards3_kit import *
from art92_cards3_scene import rows_of, preview, big, in_card, RARITY

MODULES = ['art92_cards3_dunes', 'art92_cards3_steppe', 'art92_cards3_barrens', 'art92_cards3_bosses']
ORDER = ['dune_scorpion', 'sand_skink', 'prickle_walker', 'sun_cobra', 'dust_jackal', 'dune_strider', 'dome_tortoise', 'sandstone_golem',
         'steppe_runner', 'prairie_pup', 'thunder_ram', 'grass_viper', 'storm_hawk', 'plains_bison', 'dust_devil', 'stone_sentinel',
         'bone_beetle', 'carrion_bird', 'laughing_hyena', 'clay_lizard', 'rib_stalker', 'tar_slime', 'mesa_ram', 'bone_colossus',
         'boss_desert', 'boss_steppe', 'boss_barrens']


def cards_table():
    t = {}
    for m in MODULES: t.update(importlib.import_module(m).CARDS)
    return t


def checker_share(img):
    a = np.array(img.convert('RGBA')); k = (a[..., 0].astype(np.int64) << 16) | (a[..., 1].astype(np.int64) << 8) | a[..., 2]
    p, q, r, s = k[:-1, :-1], k[:-1, 1:], k[1:, :-1], k[1:, 1:]
    return float(((p == s) & (q == r) & (p != q)).mean())


def install_card(sid, paint, forms, lines):
    t0 = time.time(); rows, focus = rows_of(paint, forms)
    sheet_ = assemble(rows); sheet_.save(P('assets/card_art/%s.png' % sid))
    p = P('data/card_art.json'); d = json.load(open(p)) if os.path.exists(p) else {}
    d[sid] = {'focus': focus, 'credit': ''}; write_keyed(p, d)
    pal = [palette_ok(r) for r in rows]; chk = [checker_share(r) for r in rows]
    inside = all(0 <= fx < r.width and 0 <= fy < r.height for (fx, fy), r in zip(focus, rows))
    ok = min(pal) >= 1.0 and max(chk) <= 0.01 and inside
    lines.append('%-16s card  palette %s  checker max %.4f  focus %s  %s  (%.1fs)' % (sid, '/'.join('%.3f' % v for v in pal), max(chk), focus, 'PASS' if ok else 'FAIL', time.time() - t0))
    preview(sid, rows, focus); big(sid, rows)
    return rows, ok


def install_field(sid, lines):
    import art92_cards3_field as F
    t0 = time.time(); sh, cells, ent, k = F.build(sid)
    sh.save(P('assets/creatures_field/%s.png' % sid)); F.save_entry(sid, ent)
    reps = [report(im, PAL, 'sprite', '%s_r%d_f%d' % (sid, r, i)) for r, row in enumerate(cells) for i, im in enumerate(row)]
    npass = sum(r['pass'] for r in reps)
    lines.append('%-16s field k %.2f  box %s eye %s hit %s  frames pass %d / %d  (%.1fs)' % (sid, k, ent['box'], ent['eye'], ent['hit'], npass, len(reps), time.time() - t0))
    for r in reps:
        if not r['pass']: lines.append('    ' + report_line(r))
    sheet(sheet_items(cells), os.path.join(PREVIEW, 'field_%s.png' % sid), scale=4, cols=6, bg=C('sand', 5), title='%s: field model, 5 forms x 6 frames, 4x' % sid)
    return cells, reps


def sheet_items(cells):
    names = ['idle A', 'idle B', 'wind-up', 'strike', 'hurt', 'felled']
    return [('%d %s' % (r, names[i]), im) for r, row in enumerate(cells) for i, im in enumerate(row)]


def contact(all_rows, path, scale=2):
    """Every picture of every species (all forms), 2x: one species per line, rows in form order."""
    W = 134 * 5 + 6 * 6; Hs = 224 + 8; ids = list(all_rows)
    out = Image.new('RGBA', (W, Hs * len(ids)), C('ui_slate', 1) + (255,))
    for j, sid in enumerate(ids):
        x = 6
        for r in all_rows[sid]: out.alpha_composite(r, (x, j * Hs + 4)); x += r.width + 6
    out = out.resize((out.width * scale, out.height * scale), Image.NEAREST); out.save(path)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; ids = args or ORDER
    do_cards = '--field' not in sys.argv; do_field = '--cards' not in sys.argv
    os.makedirs(P('assets/card_art'), exist_ok=True); os.makedirs(P('assets/creatures_field'), exist_ok=True)
    table = cards_table(); lines = []; all_rows = {}; nok = 0; nfr = 0; nfp = 0
    for sid in ids:
        if do_cards:
            paint, forms = table[sid]; rows, ok = install_card(sid, paint, forms, lines); all_rows[sid] = rows; nok += ok
        if do_field:
            cells, reps = install_field(sid, lines); nfr += len(reps); nfp += sum(r['pass'] for r in reps)
        print(lines[-1] if not do_field else lines[-1], flush=True)
    if do_cards and not args:
        for i in range(0, len(ORDER), 9):
            part = {k: all_rows[k] for k in ORDER[i:i + 9] if k in all_rows}
            contact(part, os.path.join(PREVIEW, 'contact_cards_%d.png' % (i // 9)))
    head = 'cards3 install: %d species; pictures pass %d / %d; field frames pass %d / %d' % (len(ids), nok, len(ids) if do_cards else 0, nfp, nfr)
    lines.insert(0, head)
    open(os.path.join(PREVIEW, 'report_cards3%s.txt' % ('' if not args else '_part')), 'w').write('\n'.join(lines) + '\n')
    print(head)
