# 0.92.0 (cr1): installs the Greenlands' creatures, enemies and bosses (Greenmeadow, Thornwood, Emberleaf Vale) drawn by the
# art92_cr1_*.py rigs. For each species id of region 1:
#   assets/creatures/<id>.png                      the world sheet: 15 frames a row (0-1 idle, 2-5 walk, 6 wind-up, 7 strike, 8 hurt,
#                                                  9 deep wind-up, 10 follow-through, 11-12 toward you, 13-14 away), one row per form
#                                                  (five for a creature, in data's "variants" order; one for an enemy); frame size and
#                                                  "size" unchanged, feet on row S - 3, side frames facing right
#   assets/creatures/sized/<id>_<giant|runt|alpha>.png
#                                                  the same frames drawn again at 1.3, 0.78 and 1.755 times the size (a giant, a runt, a
#                                                  giant made an alpha boss), so Creature never scales a sprite (creature.gd sheet_for)
#   data/creatures.json / data/enemies.json        only "box" of these ids: the union of what frames 0-5 draw over all forms
# The Burrow Fox is the pilot's (art92_fox.py): its sheet and box stay the pilot's; only its sized sheets are made here.
# Previews (PREVIEW_CR1, default /tmp/peek_cr1/sheets): contact/<id>_4x.png (every frame of every form, 4x), cmp/<id>_4x.png (before |
# after against BASE_CR1, default /home/claude/ag/base93/tcg-tamer), checks_cr1.txt (report() of every frame, every size).
# Run from art_src:  python3 art92_cr1_creatures.py [ids...] [--no-sized] [--no-preview] [--jobs N]
import importlib, multiprocessing, sys
import numpy as np
from art92_cr1_rig import *

MODULES = ['canine', 'boar', 'deer', 'hare', 'heavy', 'birds', 'bugs', 'blobs', 'plants', 'folk', 'odd', 'bosses', 'fox']
CREATURES = ['meadow_hopper', 'thistle_boar', 'clover_stag', 'dew_slime', 'bramble_hen', 'burrow_fox', 'honey_beetle', 'pasture_ram',
             'moss_wolf', 'capling', 'bark_stumpkin', 'hollow_owl', 'thorn_spider', 'fern_raptor', 'elder_bear', 'gloom_bat',
             'leaf_hare', 'acorn_squirrel', 'maple_stag', 'harvest_boar', 'gourd_golem', 'ember_owl', 'thorn_fox', 'scarecrow']
ENEMIES = ['foe_poacher', 'foe_snarer', 'foe_poacher_captain', 'foe_mauler', 'foe_hornet', 'foe_goblin', 'foe_goblin_spear', 'foe_goblin_shaman',
           'foe_lurker', 'foe_stump', 'foe_scarecrow', 'foe_crowcaller', 'foe_harvest_king', 'foe_gourd', 'foe_murdercrow']
BOSSES = ['boss_king_slime', 'boss_hollow_stag', 'boss_autumn']
ALL = CREATURES + ENEMIES + BOSSES
BASE = os.environ.get('BASE_CR1', '/home/claude/ag/base93/tcg-tamer')

# what was checked frame by frame on the 4x contact sheets (anatomy, every frame and form)
NOTES = {
    'meadow_hopper': 'hare: two long ears up (laid flat in wind-up/hurt), round body, big hind foot, small forepaw, cotton tail; hop cycle lifts the body, feet stay on row 29',
    'thistle_boar': 'boar: barrel body on four short legs (far pair darker), wedge head with snout disc and two tusks, thistle ridge of violet buds down the spine, thin tail',
    'clover_stag': 'deer: four long legs with the hock bent back, long neck, ears under the antlers, two antlers of dark lines (beam, brow and upper tine), pale rump, clover dapples',
    'dew_slime': 'slime: one dome, highlight top left, two eyes; squashes down in wind-up and stretches up in the strike as drawn frames',
    'bramble_hen': 'hen: round body, comb and wattle, beak, wing folded, two legs with toes, bramble tail feathers',
    'burrow_fox': 'pilot fox (art92_fox.py): unchanged base sheet; giant/runt/alpha drawn by the pilot rig at that size (k = 1 matches the pilot pixel for pixel)',
    'honey_beetle': 'beetle: domed wing cases with the seam, head and two antennae, six legs (three a side); front and back views are the weakest (small)',
    'pasture_ram': 'ram: wool body (lumpy outline), dark face and legs, one curled horn seen side on, four legs, short tail',
    'moss_wolf': 'wolf: four legs (far pair darker), deep chest, bushy tail, pointed ears, muzzle and nose, stone saddle with moss and leaves on the back',
    'capling': 'mushroom folk: broad cap with spots, stalk body with face under the cap rim, two feet',
    'bark_stumpkin': 'stump: bark body with furrows (kept off the face), two eyes and mouth in a smooth patch, twig arms, moss on top, root feet',
    'hollow_owl': 'owl: three-quarter face with facial disc and two eyes, ear tufts, folded wings, two feet with talons; no breast bars (they made a glyph)',
    'thorn_spider': 'spider: body and abdomen with thorns, eight thin legs spread wide (four a side), eyes on the head',
    'fern_raptor': 'raptor: two strong legs, long counterweight tail, small arms, long head with teeth line, fern crest',
    'elder_bear': 'bear: four heavy legs with claws, shoulder hump, round ears, muzzle; mount: back kept where the saddle sits (seat 19 / cut 25)',
    'gloom_bat': 'bat: two membrane wings (up and down beats in the walk frames), big ears, small body, feet; flies (drawn 7 px up)',
    'leaf_hare': 'hare as the hopper; ears are leaves with a midrib, a leaf on the back',
    'acorn_squirrel': 'squirrel: big curled tail, acorn-cap hat, ears, forepaws, haunch and hind foot',
    'maple_stag': 'deer (64 px): as the clover stag, darker, ruff down the neck, red antlers with a maple leaf on two tines; mount: back at seat 17 / cut 23',
    'harvest_boar': 'boar: as the thistle boar with an autumn coat and leaf ridge',
    'gourd_golem': 'golem: smooth straw-bound gourd body, vine arms and legs, gourd head with a face',
    'ember_owl': 'owl: as the hollow owl in russet and ember',
    'thorn_fox': 'fox (48 px): four legs with bark socks, bushy tail, ears, muzzle, leaf burrs on the coat',
    'scarecrow': 'Field Warden: straw body on a pole, stiff crossbar arms (side view: short stubs), patched coat, red pointed hat, face',
    'foe_poacher': 'Hedge Goblin: green skin, long pointed ears, big nose, short and wide (never a human), hood, cudgel',
    'foe_snarer': 'Goblin Archer: goblin, bow with a pale string, quiver',
    'foe_poacher_captain': 'Hobgoblin Captain: taller hobgoblin, armour pieces, blade',
    'foe_mauler': 'Hedge Mauler: boar rig, four tusks, red spines',
    'foe_hornet': 'Blight Hornet: hovering, two wing pairs, striped abdomen with sting, legs tucked',
    'foe_goblin': 'Thorn Goblin: goblin in the forest tribe outfit, dagger',
    'foe_goblin_spear': 'Goblin Stalker: goblin with a spear',
    'foe_goblin_shaman': 'Goblin Shaman: goblin with staff and glowing orb, mask feathers',
    'foe_lurker': 'Web Lurker: spider, two thick front legs with red knee bands, obsidian body; front view weak',
    'foe_stump': 'Rot Stump: rotten stump with glowing eyes, hollow mouth, shoots and fungus',
    'foe_scarecrow': 'Straw Reaver: straw man, sickle drawn as a thin hooked blade',
    'foe_crowcaller': 'Goblin Crow Caller: goblin with staff and a crow',
    'foe_harvest_king': 'Harvest King: tall straw king, crown, scythe',
    'foe_gourd': 'Gourd Fiend: gourd with a crescent grin (two square teeth), vine legs',
    'foe_murdercrow': 'Murder Crow: crow, beak, wings, two legs',
    'boss_king_slime': 'Slime King: a great dome with a crown (12 px), bubbles as lighter rings, heavy lids; wind-ups squash it down as drawn frames',
    'boss_hollow_stag': 'Hollow Stag: four long legs with hocks, hollow flank (three dark ribs over green light), moss mane, oak antlers (five tines, glowing tips, leaf clumps); the wind-up lowers the antlers at you (tilted 43 and 57 degrees), the strike charges antlers first',
    'boss_autumn': 'Harvest Warden: straw sheaf legs with rope at knee and ankle, straw kilt, wicker cage torso with embers, beam with a mantle of dead leaves, ribbed pumpkin head lit inside (triangle eyes, grin, two teeth), crow, scythe raised high behind in the wind-ups (6, 9), swept down in the strike',
}


def module_for(sid):
    for m in MODULES:
        M = importlib.import_module('art92_cr1_' + m)
        if m == 'fox' and sid == 'burrow_fox': return M
        if sid in getattr(M, 'SPECIES', {}): return M
    raise KeyError(sid)


def build(job):
    """One species: its sheets (and sized sheets), checks and previews. Returns (id, box, report lines, counts)."""
    sid, sized, preview = job
    M = module_for(sid); e, rel = species_entry(sid); S = int(e['size'])
    rows = M.rows(sid, 1.0); n_rows = len(rows)
    assert all(im.size == (S, S) for fr in rows for im in fr), sid
    assert n_rows == (1 if rel.endswith('enemies.json') else 5) and all(len(fr) == 15 for fr in rows), (sid, n_rows)
    box = list(e['box']) if sid == 'burrow_fox' else used_box([im for fr in rows for im in fr[:6]])
    if sid != 'burrow_fox': assemble(rows, S).save(P('assets/creatures/%s.png' % sid))
    reps = check_frames(sid, rows); lines = [report_line(r) for r in reps]; counts = {'1x': (sum(r['pass'] for r in reps), len(reps))}
    if sized and S < 96:
        os.makedirs(P('assets/creatures/sized'), exist_ok=True)
        for name, k in SIZES.items():
            rk = M.rows(sid, k); O = cell_size(S, k)
            assert all(im.size == (O, O) for fr in rk for im in fr), (sid, name)
            assemble(rk, O).save(P('assets/creatures/sized/%s_%s.png' % (sid, name)))
            rr = check_frames(sid, rk, '_' + name); lines += [report_line(r) for r in rr]; counts[name] = (sum(r['pass'] for r in rr), len(rr))
    if preview: previews(sid, rows, S, rel)
    return sid, rel, box, lines, counts


def previews(sid, rows, S, rel):
    """4x contact sheet of every frame and form; 4x before | after of the frames the game shows most, and of each form."""
    os.makedirs(os.path.join(PREVIEW, 'contact'), exist_ok=True); os.makedirs(os.path.join(PREVIEW, 'cmp'), exist_ok=True)
    biome = species_entry(sid)[0].get('biome', 'meadow'); bgc = {'forest': ('grass_forest', 4), 'autumn': ('grass_autumn', 4)}.get(biome, ('grass_meadow', 4))
    names = ['' if len(rows) == 1 else '%s ' % (n or 'common') for n in (species_entry(sid)[0].get('variants') or [''])]
    items = [('%s%s' % (names[r] if r < len(names) else '', FRAME_NAMES[i]), im) for r, fr in enumerate(rows) for i, im in enumerate(fr)]
    cols = 15 if S <= 32 else (10 if S <= 48 else (8 if S <= 64 else 5))
    sheet(items, os.path.join(PREVIEW, 'contact', '%s_4x.png' % sid), scale=4, cols=cols, bg=PAL.col(*bgc), title='%s: every frame of every form, 4x' % sid)
    old_p = os.path.join(BASE, 'assets/creatures/%s.png' % sid)
    if not os.path.exists(old_p): return
    old = Image.open(old_p).convert('RGBA')
    def fr(img, r, f): return img.crop((f * S, r * S, f * S + S, r * S + S))
    pick = [(0, 0, 'idle'), (0, 2, 'walk'), (0, 6, 'wind-up'), (0, 7, 'strike'), (0, 8, 'hurt'), (0, 11, 'toward'), (0, 13, 'away')]
    if len(rows) > 1: pick += [(r, 0, (species_entry(sid)[0]['variants'][r] or 'common')) for r in range(1, len(rows))]
    sys.path.insert(0, '/home/claude/ag/art'); import compare_pilot as cp
    new = assemble(rows, S)
    its = [(lab, fr(old, r, f), fr(new, r, f)) for r, f, lab in pick]
    cp.pairs_sheet(its, 4 if S <= 64 else 2, 4 if S <= 48 else 3, '%s, %dx: before (0.91) | after (0.92)' % (sid, 4 if S <= 64 else 2), os.path.join(PREVIEW, 'cmp', '%s_4x.png' % sid), bg=PAL.col(*bgc))


def main(argv):
    sized = '--no-sized' not in argv; preview = '--no-preview' not in argv; jobs = 1
    if '--jobs' in argv: jobs = int(argv[argv.index('--jobs') + 1])
    ids = [a for a in argv if a in ALL] or ALL
    work = [(sid, sized, preview) for sid in ids]
    if jobs > 1:
        with multiprocessing.Pool(jobs) as pool: out = pool.map(build, work, chunksize=1)
    else: out = [build(w) for w in work]
    os.makedirs(PREVIEW, exist_ok=True); log = []
    for sid, rel, box, lines, counts in out:                         # data files: one writer, only these ids' "box"
        if sid != 'burrow_fox': update_data(rel, sid, box)
        msg = '%-20s box %-18s field k %-5s %s' % (sid, box, ('%.2f' % field_k(box)), '  '.join('%s %d/%d' % (k, a, b) for k, (a, b) in counts.items()))
        print(msg); log.append(msg); log += ['    ' + NOTES.get(sid, '')] + ['    ' + l for l in lines if 'FAIL' in l]
    tot = {}
    for _, _, _, _, counts in out:
        for k, (a, b) in counts.items(): tot.setdefault(k, [0, 0]); tot[k][0] += a; tot[k][1] += b
    summ = 'report(): ' + ', '.join('%s %d of %d pass' % (k, a, b) for k, (a, b) in tot.items())
    print(summ); log.insert(0, summ)
    open(os.path.join(PREVIEW, 'checks_cr1.txt'), 'w').write('\n'.join(log) + '\n')
    open(os.path.join(PREVIEW, 'anatomy_cr1.txt'), 'w').write('\n'.join('%s: %s' % (k, NOTES[k]) for k in ALL) + '\n')


if __name__ == '__main__':
    main(sys.argv[1:])
