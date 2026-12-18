# 0.92.0 (cards4): installs region 4's creature card pictures and field models (CARD_SPEC.md): The High Reaches (Frostreach, Emberfall,
# Glimmer Highlands), the ruins' creatures and the deep bosses, 37 species. For each species id here it writes:
#   assets/card_art/<id>.png          the card pictures: 5 rows (Common, Uncommon, Rare at 124 x 100; Epic 134 x 104; Mythic 134 x 224),
#                                     stacked at y 0, 100, 200, 300, 404 (134 x 628), each a 1:1 crop of the form's own painting
#   assets/creatures_field/<id>.png   the field model: 5 rows (forms) x 6 frames of 80 x 64 (idle A, idle B, wind-up, strike, hurt,
#                                     felled), facing right, feet on row 61 (art92_cards4_field.py)
#   data/card_art.json, data/field.json   only these ids' keys ({"focus": [[x, y] per row], "credit": ""}; {"box", "eye", "hit"}),
#                                     every other key and the file's own layout kept
# Re-runnable on a merged tree, byte-identical on a re-run. Previews (PREVIEW_CARDS4, default /tmp/peek_cards4/sheets): contact sheets
# at 4x of every picture and field model, before (the old card drawing, the old table sprite) | after, and checks_cards4.txt.
# Run from art_src:  python3 art92_cards4.py [ids...] [--no-preview] [--no-field] [--no-pics] [--jobs N]
import importlib, json, multiprocessing, os, sys
import numpy as np
from PIL import Image, ImageDraw
from art92_cards4_kit import *            # noqa: F401,F403
import art92_cards4_field as FIELD
import art92_cr4_rig as RIG

MODS = ['art92_cards4_tundra', 'art92_cards4_volcanic', 'art92_cards4_crystal', 'art92_cards4_ruins', 'art92_cards4_bosses']
SPECIES = ['snow_hare', 'frost_lynx', 'tusk_seal', 'ice_golem', 'woolly_yak', 'rime_wisp', 'snowcap_penguin', 'winter_elk',
           'cinder_imp', 'magma_slime', 'ash_hound', 'ember_salamander', 'lava_golem', 'soot_bat', 'furnace_beetle', 'ember_drake',
           'shard_lizard', 'prism_moth', 'crystal_golem', 'geode_crab', 'glimmer_wisp', 'quartz_ram', 'star_stag', 'gem_serpent',
           'rust_knight', 'tomb_scarab', 'candle_wisp', 'mimic', 'gargoyle', 'archive_serpent',
           'boss_tundra', 'boss_volcanic', 'boss_crystal', 'boss_iron_warden', 'boss_wyrm', 'boss_lich_owl', 'boss_final']
BASE = os.environ.get('BASE_CARDS4', '/home/claude/ag/base96/tcg-tamer')
OLD_BG = {'tundra': 'tundra', 'volcanic': 'volcanic', 'crystal': 'crystal', 'ruin': 'boss', 'boss': 'boss'}


def pic_fn(sid):
    for m in MODS:
        M = importlib.import_module(m)
        if sid in getattr(M, 'PICS', {}): return M.PICS[sid]
    raise KeyError(sid)


def forms_of(sid):
    return FIELD.species_parts(sid)[2]


def pictures(sid):
    """The five tall pictures of a species and its focus points: (sheet 134 x 628, focus rows, the five tall images)."""
    fn = pic_fn(sid); forms = forms_of(sid); talls = []; foc = None
    for fi in range(5):
        im, fp = fn(fi, forms[fi]); talls.append(snap(RIG.tidy(snap(im))))          # a 2 x 2 checker (a 45-degree line) loses it: no dither
        if fi == 0: foc = fp
    return crop_rows(talls), row_focus(*foc), talls


def rows_of(sheet_):
    return [sheet_.crop((0, y, w, y + h)) for (w, h), y in zip(ROW_SIZE, ROW_Y)]


def check_pictures(sid, sheet_, focus):
    """Every row at its size, palette colours only, no transparent pixel inside its window, focus inside its row."""
    out = []; ok = True
    for r, im in enumerate(rows_of(sheet_)):
        a = np.array(im); holes = int((a[..., 3] < 255).sum()); rep = report(im, PAL, 'tile', '%s_pic%d' % (sid, r))
        fx, fy = focus[r]; inside = 0 <= fx < im.width and 0 <= fy < im.height
        good = holes == 0 and rep['palette'] >= 1.0 and rep['checker'] <= 0.01 and inside
        ok &= good
        out.append('%-22s %dx%d  holes %d  palette %.3f  checker %.3f  grain %.3f  focus %s %s' % (rep['name'], im.width, im.height, holes, rep['palette'], rep['checker'],
                                                                                                 rep['grain'], focus[r], 'PASS' if good else 'FAIL'))
    return ok, out


def check_field(sid, cells):
    """report() on every field frame, as a sprite (the felled frame's motes of essence are separate pieces: up to 5 allowed there)."""
    out = []; n = 0; passed = 0
    for r, row in enumerate(cells):
        for i, im in enumerate(row):
            rep = report(im, PAL, 'sprite', '%s_f%d.%d' % (sid, r, i), parts=6 if i == 5 else 1)
            n += 1; passed += rep['pass']
            if not rep['pass']: out.append('    ' + report_line(rep))
    return passed, n, out


def install(job):
    sid, do_pics, do_field, preview = job
    log = []; res = {'sid': sid}
    if do_pics:
        sh, focus, talls = pictures(sid)
        sh.save(P('assets/card_art/%s.png' % sid))
        ok, lines = check_pictures(sid, sh, focus)
        res['focus'] = focus; res['pic_ok'] = ok; log += lines
        if preview: preview_pics(sid, sh, talls)
    if do_field:
        fsheet, cells, ent, k = FIELD.build(sid)
        fsheet.save(P('assets/creatures_field/%s.png' % sid))
        res['field'] = ent; res['k'] = k
        p_, n_, lines = check_field(sid, cells)
        res['field_pass'] = (p_, n_); log.append('%-22s field k %.2f  report %d/%d  %s' % (sid, k, p_, n_, ent)); log += lines
        if preview: preview_field(sid, fsheet)
    res['log'] = log
    return res


# ------------------------------------------------------------------ previews: before | after at 4x
def old_picture(sid, r):
    """The old card drawing of a form, as the old staging most often drew it: the zone's backdrop with the old 'stand' frame on it."""
    e = {s['id']: s for s in json.load(open(os.path.join(BASE, 'data/creatures.json')))}[sid]
    bg = Image.open(os.path.join(BASE, 'assets/cards/bgx_%s.png' % OLD_BG.get(e.get('biome', 'boss'), 'boss'))).convert('RGBA')
    out = Image.new('RGBA', (124, 100)); out.alpha_composite(bg.crop((58, 30, 182, 130)))
    m = e['art']['m']; tier = Image.open(os.path.join(BASE, 'assets/cards_m/%s.png' % sid)).convert('RGBA')
    fr = tier.crop((0, r * m['h'], m['w'], r * m['h'] + m['h']))
    out.alpha_composite(fr, ((124 - m['w']) // 2, max(0, 92 - m['h'])))
    return out


def preview_pics(sid, sh, talls):
    os.makedirs(os.path.join(PREV, 'pics'), exist_ok=True)
    rows = rows_of(sh); sc = 4; pad = 8
    W_ = (124 + 134) * sc + pad * 3; H_ = sum(max(100, rr.height) * sc + pad for rr in rows[:4]) + pad + 16
    out = Image.new('RGBA', (W_ + 134 * sc + pad, max(H_, 224 * sc + pad * 2 + 16)), (40, 40, 48, 255)); d = ImageDraw.Draw(out)
    d.text((pad, 2), '%s: before (old card drawing) | after (cards4), 4x' % sid, fill=(230, 230, 230))
    y = 16
    for r in range(4):
        old = old_picture(sid, min(r, 4)).resize((124 * sc, 100 * sc), Image.NEAREST)
        out.alpha_composite(old, (pad, y))
        new = rows[r].resize((rows[r].width * sc, rows[r].height * sc), Image.NEAREST)
        out.alpha_composite(new, (pad * 2 + 124 * sc, y)); y += max(100, rows[r].height) * sc + pad
    out.alpha_composite(rows[4].resize((134 * sc, 224 * sc), Image.NEAREST), (W_, 16))
    out.save(os.path.join(PREV, 'pics', '%s_4x.png' % sid))


def preview_field(sid, fsheet):
    os.makedirs(os.path.join(PREV, 'field'), exist_ok=True)
    e = {s['id']: s for s in json.load(open(os.path.join(BASE, 'data/creatures.json')))}[sid]; S = int(e['size'])
    world = Image.open(os.path.join(BASE, 'assets/creatures/%s.png' % sid)).convert('RGBA'); bx = e.get('box', [0, 0, S, S])
    k = max(1, min(3, int(min(76.0 / bx[2], 58.0 / bx[3])))) if bx[2] <= 76 and bx[3] <= 58 else 1
    sc = 4; cw, ch = 80, 64; bgc = (214, 190, 140, 255)
    out = Image.new('RGBA', (cw * 12 * sc // 2 + 24, ch * 5 * sc // 2 + 24 + 16), (40, 40, 48, 255)); d = ImageDraw.Draw(out)
    d.text((6, 2), '%s field: before (world sprite at %dx, as the old table drew it) | after (frames 0-5), 2x' % (sid, k), fill=(230, 230, 230))
    for r in range(5):
        for i, f_ in enumerate((0, 1, 6, 7, 8)):
            cell = Image.new('RGBA', (cw, ch), bgc)
            fr = world.crop((f_ * S + bx[0], r * S + bx[1], f_ * S + bx[0] + bx[2], r * S + bx[1] + bx[3]))
            if k > 1: fr = fr.resize((fr.width * k, fr.height * k), Image.NEAREST)
            if fr.width > cw or fr.height > ch: fr = fr.crop((0, 0, min(cw, fr.width), min(ch, fr.height)))
            cell.alpha_composite(fr, ((cw - fr.width) // 2, max(0, 61 - fr.height)))
            out.alpha_composite(cell.resize((cw * 2, ch * 2), Image.NEAREST), (6 + i * cw * 2, 18 + r * ch * 2))
        for i in range(6):
            cell = Image.new('RGBA', (cw, ch), bgc); cell.alpha_composite(fsheet.crop((i * cw, r * ch, i * cw + cw, r * ch + ch)))
            out.alpha_composite(cell.resize((cw * 2, ch * 2), Image.NEAREST), (18 + (5 + i) * cw * 2, 18 + r * ch * 2))
    out.save(os.path.join(PREV, 'field', '%s_2x.png' % sid))


# ------------------------------------------------------------------ data files, by key, in the file's own layout
def save_keys(rel, entries):
    """Add or replace these keys of a JSON object file, keeping every other key and the file's layout: a file written with indent=1
    (one value per line) stays so with new keys appended; otherwise one key per line, sorted."""
    p = P(rel); text = open(p).read() if os.path.exists(p) else ''
    d = json.loads(text) if text.strip() else {}
    indented = bool(text) and '\n "' in text and ': {\n' in text
    for k, v in entries.items(): d[k] = v
    if indented: open(p, 'w').write(json.dumps(d, indent=1) + '\n'); return
    ks = sorted(d.keys())
    lines = ['{'] + ['%s: %s%s' % (json.dumps(k), json.dumps(d[k], separators=(', ', ': ')), ',' if i < len(ks) - 1 else '') for i, k in enumerate(ks)] + ['}']
    open(p, 'w').write('\n'.join(lines) + '\n')


def main(argv):
    do_pics = '--no-pics' not in argv; do_field = '--no-field' not in argv; preview = '--no-preview' not in argv
    jobs = int(argv[argv.index('--jobs') + 1]) if '--jobs' in argv else 1
    ids = [a for a in argv if a in SPECIES] or SPECIES
    os.makedirs(P('assets/card_art'), exist_ok=True); os.makedirs(P('assets/creatures_field'), exist_ok=True); os.makedirs(PREV, exist_ok=True)
    work = [(sid, do_pics, do_field, preview) for sid in ids]
    if jobs > 1:
        with multiprocessing.Pool(jobs) as pool: out = pool.map(install, work, chunksize=1)
    else: out = [install(w) for w in work]
    pics = {r['sid']: {'focus': r['focus'], 'credit': ''} for r in out if 'focus' in r}
    fields = {r['sid']: r['field'] for r in out if 'field' in r}
    if pics: save_keys('data/card_art.json', pics)
    if fields: save_keys('data/field.json', fields)
    log = []
    for r in out: log += r['log']
    tp = sum(r['field_pass'][0] for r in out if 'field_pass' in r); tn = sum(r['field_pass'][1] for r in out if 'field_pass' in r)
    pk = sum(1 for r in out if r.get('pic_ok')); pn = sum(1 for r in out if 'pic_ok' in r)
    summ = 'TOTAL pictures %d/%d species pass   field frames report %d/%d' % (pk, pn, tp, tn)
    log.append(summ); print('\n'.join(l for l in log if 'FAIL' in l or l.startswith('TOTAL') or ' field k ' in l))
    if not [a for a in argv if a in SPECIES]: open(os.path.join(PREV, 'checks_cards4.txt'), 'w').write('\n'.join(log) + '\n')


if __name__ == '__main__':
    main(sys.argv[1:])
