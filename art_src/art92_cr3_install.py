# 0.92.0 (cr3): writes every Drylands creature, enemy and boss sheet into the game (assets/creatures/<id>.png), keeps each sheet's
# layout (15 frames x its rows, its own frame size, feet on the row they stood on before) and sets each id's "box" in its data file
# (data/creatures.json or data/enemies.json; only that key, in the file's own layout). Then the checks and the 4x sheets.
#   python3 art92_cr3_install.py            every species of region 3
#   python3 art92_cr3_install.py id id ...  only these          (--no-sized: skip the giant, runt and alpha sheets)
# Re-runnable on a merged tree: it touches only the ids listed in FAMILIES below.
import sys, os, json, importlib, time
import numpy as np
from art92_cr3_rig import *

BASE = os.environ.get('CR3_BASE', '/home/claude/ag/base93/tcg-tamer')       # the untouched art, for the before | after sheets
FAMILIES = [
    ('art92_cr3_canids', ['dust_jackal', 'laughing_hyena', 'foe_dusthyena']),
    ('art92_cr3_hoofed', ['thunder_ram', 'mesa_ram', 'plains_bison']),
    ('art92_cr3_reptiles', ['sand_skink', 'clay_lizard', 'sun_cobra', 'grass_viper', 'foe_dunestalker']),
    ('art92_cr3_bugs', ['dune_scorpion', 'bone_beetle', 'foe_scarab']),
    ('art92_cr3_birds', ['steppe_runner', 'dune_strider', 'carrion_bird', 'foe_vulture', 'storm_hawk']),
    ('art92_cr3_misc', ['dome_tortoise', 'prairie_pup', 'prickle_walker', 'dust_devil', 'tar_slime', 'foe_gravewisp']),
    ('art92_cr3_bones', ['foe_bonehound', 'rib_stalker', 'bone_colossus']),
    ('art92_cr3_golems', ['sandstone_golem', 'stone_sentinel']),
    ('art92_cr3_folk', ['foe_raider', 'foe_hexer', 'foe_warlord', 'foe_marauder', 'foe_howler', 'foe_khan', 'foe_bonepicker', 'foe_gravewarden', 'foe_ossuary']),
    ('art92_cr3_bosses', ['boss_desert', 'boss_steppe', 'boss_barrens']),
]
ZONE_BG = {'desert': PAL.col('desert', 4), 'steppe': PAL.col('grass_steppe', 4), 'barrens': PAL.col('barrens', 4)}
FULL_NAMES = FRAME_NAMES


def zone_of(sid):
    e, _ = species_entry(sid); return e['biome'] if e['biome'] in ZONE_BG else {'boss_desert': 'desert', 'boss_steppe': 'steppe', 'boss_barrens': 'barrens'}.get(sid, 'desert')


def install(sid, mod, out_lines):
    e, rel = species_entry(sid); S = int(e['size'])
    t0 = time.time(); rs = mod.rows(sid)
    old = Image.open(P('assets/creatures/%s.png' % sid))
    want = old.size; nrows = want[1] // S
    assert len(rs) == nrows, (sid, len(rs), nrows)
    sh = assemble(rs, S); assert sh.size == want, (sid, sh.size, want)
    sh.save(P('assets/creatures/%s.png' % sid))
    box = used_box([im for fr in rs for im in fr[:6]])                       # the standing frames of every form, as the old generator did
    old_box = list(e['box']); update_data(rel, sid, box)
    rep = check_frames(sid, rs); npass = sum(r['pass'] for r in rep)
    out_lines.append('%-18s %2d px  %d rows  box %s -> %s  frames pass %d / %d  (%.1fs)' % (sid, S, nrows, old_box, box, npass, len(rep), time.time() - t0))
    for r in rep:
        if not r['pass']: out_lines.append('    ' + report_line(r))
    worst = max(rep, key=lambda r: r['specks']); out_lines.append('    worst specks: ' + report_line(worst))
    if SIZED_ON and S < 96: rep += install_sized(sid, mod, S, out_lines)
    # 4x: every frame of every form, on the zone's ground
    bg = ZONE_BG[zone_of(sid)]
    items = [('%s %s' % (FULL_NAMES[i], (e['variants'][r] or 'common') if r < len(e['variants']) else ''), im) for r, fr in enumerate(rs) for i, im in enumerate(fr)]
    sheet(items, os.path.join(PREVIEW, 'all_%s.png' % sid), scale=4, cols=15, bg=bg, title='%s: every frame of every form, 4x' % sid)
    # before | after, form 0, every frame
    if os.path.exists(os.path.join(BASE, 'assets/creatures/%s.png' % sid)):
        ob = Image.open(os.path.join(BASE, 'assets/creatures/%s.png' % sid)).convert('RGBA')
        pairs = [('old ' + FULL_NAMES[i], ob.crop((i * S, 0, i * S + S, S))) for i in range(15)] + [('new ' + FULL_NAMES[i], rs[0][i]) for i in range(15)]
        sheet(pairs, os.path.join(PREVIEW, 'ba_%s.png' % sid), scale=4, cols=15, bg=bg, title='%s: before (top) | after (bottom), 4x' % sid)
    return rep


def install_sized(sid, mod, S, out_lines):
    """0.92.0: a giant, a runt and an alpha of this species drawn at that size (SIZES: 1.3, 0.78, 1.755; frames 42/26/56, 62/38/84,
    84/50/112 px for a 32, 48 and 64 px species), never scaled pixels: assets/creatures/sized/<id>_<giant|runt|alpha>.png, 15 frames a row,
    the same rows as the base sheet, feet on the frame's third row from the bottom. creature.gd (sheet_for) finds them by name."""
    os.makedirs(P('assets/creatures/sized'), exist_ok=True); reps = []; prev = []
    nrows = Image.open(P('assets/creatures/%s.png' % sid)).height // S
    for name, k in SIZES.items():
        rk = mod.rows(sid, k); O = cell_size(S, k)
        assert len(rk) == nrows and all(len(fr) == 15 and all(im.size == (O, O) for im in fr) for fr in rk), (sid, name)
        assemble(rk, O).save(P('assets/creatures/sized/%s_%s.png' % (sid, name)))
        rr = check_frames(sid, rk, '_' + name); reps += rr
        out_lines.append('  %-8s %3d px  frames pass %d / %d' % (name, O, sum(r['pass'] for r in rr), len(rr)))
        prev += [('%s %s' % (name, FULL_NAMES[i]), rk[0][i]) for i in (0, 2, 6, 7, 9, 11, 13)]
    e, _ = species_entry(sid)
    sheet(prev, os.path.join(PREVIEW, 'sized_%s.png' % sid), scale=2, cols=7, bg=ZONE_BG[zone_of(sid)], title='%s: giant, runt, alpha (form 0), 2x' % sid)
    return reps


SIZED_ON = '--no-sized' not in sys.argv


if __name__ == '__main__':
    only = set(a for a in sys.argv[1:] if not a.startswith('--')); lines = []; allrep = []
    for modname, ids in FAMILIES:
        todo = [i for i in ids if not only or i in only]
        if not todo: continue
        mod = importlib.import_module(modname)
        for sid in todo: allrep += install(sid, mod, lines)
    lines.insert(0, 'cr3 install: %d frames checked, %d pass' % (len(allrep), sum(r['pass'] for r in allrep)))
    path = os.path.join(PREVIEW, 'report_cr3%s.txt' % ('' if not only else '_part'))
    open(path, 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
