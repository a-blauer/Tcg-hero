# 0.92.0 (cr4): installs the High Reaches' creatures, enemies and bosses (Emberfall, Glimmer Highlands, Frostreach), and the bosses of
# the deep ruins and the Sealed Vault, drawn by the art92_cr4_*.py rigs; and the cave and ruin creatures, which live under every region
# and were drawn by no region's helper (art92_cr4_under.py). For each species id here:
#   assets/creatures/<id>.png                      the world sheet: 15 frames a row (0-1 idle, 2-5 walk, 6 wind-up, 7 strike, 8 hurt,
#                                                  9 deep wind-up, 10 follow-through, 11-12 toward you, 13-14 away), one row per form
#                                                  (five for a creature, in data's "variants" order; one for an enemy); frame size and
#                                                  "size" unchanged, feet on row S - 3, side frames facing right
#   assets/creatures/sized/<id>_<giant|runt|alpha>.png
#                                                  the same frames drawn again at 1.3, 0.78 and 1.755 times the size (a giant, a runt, a
#                                                  giant made an alpha boss) for the region 1 helper's creature.gd (sheet_for), so a
#                                                  creature is never scaled at runtime; not for the 96 px bosses, which are never scaled
#   data/creatures.json / data/enemies.json        only "box" of these ids: the union of what frames 0-5 draw over all forms
# Previews (PREVIEW_CR4, default /tmp/peek_cr4/sheets): contact/<id>_4x.png (every frame of every form), cmp/<id>.png (before | after
# against BASE_CR4, default /home/claude/ag/base93/tcg-tamer), checks_cr4.txt (report() of every frame, every size).
# The generator only writes these ids' files and boxes, so it can be re-run on a merged tree.
# Run from art_src:  python3 art92_cr4_creatures.py [ids...] [--no-sized] [--no-preview] [--jobs N]
import importlib, multiprocessing, sys
import numpy as np
from art92_cr4_rig import *

MODULES = ['hounds', 'hoofed', 'hare', 'lizards', 'bosses', 'golems', 'floaters', 'small', 'bugs', 'folk', 'deep', 'under']
CREATURES = ['snow_hare', 'frost_lynx', 'tusk_seal', 'ice_golem', 'woolly_yak', 'rime_wisp', 'snowcap_penguin', 'winter_elk',
             'cinder_imp', 'magma_slime', 'ash_hound', 'ember_salamander', 'lava_golem', 'soot_bat', 'furnace_beetle', 'ember_drake',
             'shard_lizard', 'prism_moth', 'crystal_golem', 'geode_crab', 'glimmer_wisp', 'quartz_ram', 'star_stag', 'gem_serpent']
ENEMIES = ['foe_rimestalker', 'foe_troll', 'foe_troll_chief', 'foe_yeti', 'foe_chillwraith',
           'foe_cultist', 'foe_cinder', 'foe_pyre_priest', 'foe_magmahound', 'foe_slaggolem',
           'foe_ghoul', 'foe_cutter', 'foe_baron', 'foe_shardstalker', 'foe_prismeye']
BOSSES = ['boss_tundra', 'boss_volcanic', 'boss_crystal', 'boss_broodmother', 'boss_iron_warden', 'boss_wyrm', 'boss_lich_owl', 'boss_final']
UNDER = ['cave_bat', 'ore_crawler', 'blind_newt', 'stalag_crab', 'gloom_slime', 'tunnel_worm',          # the caves'
         'rust_knight', 'tomb_scarab', 'candle_wisp', 'mimic', 'gargoyle', 'archive_serpent']             # the ruins'
ALL = CREATURES + ENEMIES + BOSSES + UNDER
BASE = os.environ.get('BASE_CR4', '/home/claude/ag/base93/tcg-tamer')
ZONE = {'tundra': ('snow', 3), 'volcanic': ('ash', 2), 'crystal': ('ground_crystal', 3), 'boss': ('basalt', 3), 'cave': ('basalt', 2), 'ruin': ('stone_warm', 2)}

# what was checked frame by frame on the 4x contact sheets (anatomy, every frame and form)
NOTES = {
    'snow_hare': 'hare (region 1 hare rig): two long ears with small black tips (laid back in wind-up and hurt), arched back, big hind leg with a long foot, short forelegs, white tuft; hop cycle; feet on row 29',
    'frost_lynx': 'cat: four legs (far pair a step darker), big round paws, long hind legs with the hock high, stub tail with a black tip, tufted ears, cheek ruff, slate spots',
    'tusk_seal': 'walrus: one sack of a body lying on the ground, two front flippers (far one darker), hind flippers trailing, raised head with bristled muzzle and two ivory tusks; humps to move, rears and flops to attack',
    'ice_golem': 'golem: hunched ice body, head low and forward with glowing eyes, round shoulder, two long arms with block fists (far arm darker), two short legs, ice spikes on the back and shoulder',
    'woolly_yak': 'ox: four short legs with hooves under a fur skirt, shoulder hump, low head with a pale muzzle, forelock and two cream horns, rope tail with tuft; mount: back line on row 34 (cut 27)',
    'rime_wisp': 'spirit: round body, snow-cloud crest, fin, two eyes, curling tail; floats (lowest pixel above the feet row)',
    'snowcap_penguin': 'penguin: upright body, white front, beak and two feet, flippers; waddle tilts side to side',
    'winter_elk': 'elk: four long legs with hocks and hooves, deep chest, neck at 45 degrees with a dark mane under it, pale rump, ears, backswept antlers with forward tines (lines); mount: back on row 37 (cut 24)',
    'cinder_imp': 'imp: two legs, pot belly, two arms (the near one throws sparks), horns, pointed ear, long nose, small bat wings on the back, thin tail with a flame tip',
    'magma_slime': 'slime: one dome with crust plates and glowing cracks, two eyes; squash and stretch drawn per frame; no loose drops',
    'ash_hound': 'sighthound: four long legs (far pair darker), deep chest and tuck-up, long head, tall ears, ember stripes as lines, spikes on the spine, flame on the tail tip',
    'ember_salamander': 'lizard: long low body, four sprawling legs with toes, round head, pale belly band, spots, flame on the tail tip',
    'lava_golem': 'golem: hunched basalt body with boulders, glowing seams, ember eyes, round shoulder, long arms with round fists, short legs, obsidian spikes on the back',
    'soot_bat': 'bat: round body, one big eye with a red iris, two horns, two wings (far one behind) that beat in the walk frames, whip tail; flies',
    'furnace_beetle': 'beetle: domed shell with glowing seam and rim, shield and one curved horn, six legs (three a side, far side darker); front/back show both sides',
    'ember_drake': 'dragon: four legs (far pair darker), two bat wings joined at the shoulders (folded when walking, raised in wind-up, thrown forward in the strike with fire), long neck, horned head, spade tail with spikes',
    'shard_lizard': 'lizard: long low body, four sprawling legs, pointed head, cyan crystal shards on the spine, whip tail',
    'prism_moth': 'moth: small white body, two pairs of wings seen as one (far wing behind), feathery antennae, short dangling legs; flutters low',
    'crystal_golem': 'golem: hunched violet body, pink crystal clusters on the back and shoulder, white eyes, long arms (the near one thrusts to fire), short legs',
    'geode_crab': 'crab: drawn face on in every frame (crabs walk sideways): wide rock shell with a violet crystal cluster, two eyes, two claws (right one bigger) with two fingers each, four legs a side',
    'glimmer_wisp': 'star wisp: four faceted points round a bright heart, two eyes, pink comet tail; flies',
    'quartz_ram': 'ram: fleece body (lumpy outline), grey face and legs with hooves, pink crystal horns spiralling round the ears, cyan crystals on the back',
    'star_stag': 'deer: four long thin legs with hooves, violet mane, plumed tail, golden backswept antlers with violet tips (lines)',
    'gem_serpent': 'snake: coiled body with pink diamonds, raised neck in an S, head with two short horns, slit eye, pale belly; rears and lunges',
    'foe_rimestalker': 'Frost Goblin: goblin (long ears out behind, long nose, hunched, pot belly, thin arms, bare-footed in boots), fur wrap and white hood, spear; thrusts',
    'foe_troll': 'Ice Troll: troll kin of the hobgoblins (never a human): blue skin, white hair, long drooping ears, tusks, long arms, a hide shirt, a club; overhead smash',
    'foe_troll_chief': 'Troll Chieftain: bigger troll, ice crown and horns, ice-blue cape, spiked ice club',
    'foe_yeti': 'Snow Yeti: shaggy white ape, blue face with fangs, small blue horns, blue hands and feet, long arms; roars and slams',
    'foe_chillwraith': 'Chill Wraith: hooded shroud with two cold eyes, ragged hem in wisps, thin icy claws (one reaches out); floats',
    'foe_cultist': 'Ash Goblin: goblin, grey skin, dark robe and hood with red trim, ember eyes, torch',
    'foe_cinder': 'Cinder Hobgoblin: hobgoblin (barrel chest, jaw and tusks, short swept ears), cracked skin with fire in the cracks, horns, straps, pauldron, axe',
    'foe_pyre_priest': 'Pyre Shaman: big goblin in a red robe and hood with gold trim, gold horns, dark cape, fire staff',
    'foe_magmahound': 'Magma Hound: heavy hound, black hide with molten cracks, flame mane on the neck, blazing tail, glowing mouth',
    'foe_slaggolem': 'Slag Golem: faceted slag body with molten seams and a furnace core, round shoulder, long arms with block fists, short legs',
    'foe_ghoul': 'Prism Ghoul: gaunt hunched goblin, violet skin, cyan crystals breaking out of the back, claws, knife',
    'foe_cutter': 'Shard Goblin: goblin miner, cap with a cyan lamp, vest, pick with a crystal',
    'foe_baron': 'Hobgoblin Baron: hobgoblin in a violet coat with cyan trim, cape, crystal crown, gloves, a blade; lunges',
    'foe_shardstalker': 'Shard Stalker: scorpion, two pincers, eight legs, jointed tail over the back with a crystal sting, cyan crystals on the back',
    'foe_prismeye': 'Prism Eye: an eye in a violet crystal shell, shards all round, cyan iris that blazes when it fires; floats',
    'boss_tundra': 'The Glacier Heart: four pillar legs with ice claws (far pair darker), hunched mass, six ice spikes that stand taller when it rears, ice plates, red heart in a window of dark ice, heavy head with two ice tusks; rears (6, 9) then slams (7)',
    'boss_volcanic': 'The Cinder Tyrant: two great legs (heavy thigh, thick shin, three-clawed foot; far leg darker), long balancing tail, short arms, obsidian spikes, magma cracks and a molten underside, huge jaw of fire; rears roaring (6, 9), bites down (7)',
    'boss_crystal': 'The Prism Sovereign: crowned crystal queen, a wide fan of crystal behind the head, a wide bell gown of crystal panels (one pink, one cyan) with crystals grown along the hem, two arms, sceptre with a prism; sceptre raised (6, 9), thrust out (7)',
    'boss_broodmother': 'The Broodmother: eight legs (four a side, far four darker), abdomen with red marks and spikes, egg sac at the spinnerets, eye cluster, two fangs; crouches (6, 9) and pounces (7)',
    'boss_iron_warden': 'The Iron Warden: riveted iron body with a barred cage chest lit blue, helm with a visor slit and a horn, bell pauldron, two arms with gauntlets, two legs with knee plates; fists high (6, 9), slam (7)',
    'boss_wyrm': 'The Deep Wyrm: coiled serpent body in a lava pool, neck reared in an S with spines, horned head with swept fins, jaw of fire; rears (6, 9), lunges breathing fire (7)',
    'boss_lich_owl': 'The Pale Scholar: ghost owl in a mortarboard with a gold tassel, glowing eyes, beak, ear tufts, barred breast, a book under the wing (opened to cast), ragged ghostly hem; wing and book raised (6, 9)',
    'cave_bat': 'Cave Bat: round furry body, two ears taller than its head (pink inside, the far one behind), pug snout with a nose leaf, pin eyes, two wings (far one behind) with arm and finger bones, two hind feet hooked under; screams with fangs to strike; flies',
    'ore_crawler': 'Ore Crawler: pill bug of seven stone plates, seven short legs on the near side (the far ones hidden under the low plates), two long feelers, two mandibles that open, forked tail spikes, ore nuggets on its back; rears (6, 9), bites (7)',
    'blind_newt': 'Blind Newt: pale soft newt, wide flat head, three feathery gills a side (far ones behind), four short splayed legs (far pair darker), long flat tail with a fin, eyes only dots; rears and gapes (6, 9), snaps (7)',
    'stalag_crab': 'Stalag Crab: face on as crabs walk, a boulder of a shell in rock planes with three stalagmites, four legs a side, two stubby claws and two eye stalks from under the front; at rest it hides as a rock (legs drawn in); lifts (6, 9), slams (7)',
    'gloom_slime': 'Gloom Slime: dark jelly dome with a cut gem inside (lit table, dark pavilion), a crystal on its crown, wet highlight, two eyes; squash and stretch hops; the gem blazes to strike',
    'tunnel_worm': 'Tunnel Worm: great ringed worm, the back half along the ground in a crawling wave, the front reared to a blunt head that is all mouth (round lip, ring of teeth), pale underside, no eyes; rears (6, 9), lunges biting (7)',
    'rust_knight': 'Rust Knight: an empty suit of iron armor (folk rig): closed helm with a visor slit and two cold lights, red plume, breastplate and pauldrons with rust patches, gauntlets, greaves, sword; two arms, two legs; sword raised (6, 9), cut down (7)',
    'tomb_scarab': 'Tomb Scarab: domed wing cases with a gold rim and gold marks, shield, head with a toothed rake and a short horn, three legs a side (far three darker, front pair broad); rears (6), opens its wing cases (9), charges (7)',
    'candle_wisp': 'Candle Wisp: a stub of candle on its brass dish, drips of wax, a face in the wax, wick and flame (grows to wind up, flares to strike); floats',
    'mimic': 'Mimic: treasure chest three-quarter on: planks, metal bands, lock plate, domed lid that is its jaw (opens about the back hinge), teeth on both edges, eyes in the dark, a long tongue, two little horns; hops to move',
    'gargoyle': 'Gargoyle: stone demon squatting on bent legs with clawed feet, hunched, two stone bat wings at the shoulders (far one behind), long swept horns, pointed ear, snout with fangs, glowing eyes, tail with a spade; wings up and claw raised (6, 9), lunge (7)',
    'archive_serpent': 'Archive Serpent: coiled snake (serpent rig) with its forebody raised, gold bands round the body, a fan crest behind the head, pale belly; rears (6, 9), strikes (7)',
    'boss_final': 'The Hollow King: tall robed king, black robes edged with gold, cape, crown of gold spikes, hollow face with two gold eyes, a crack of light in the breast, staff with a ring; staff raised (6, 9), thrust (7)',
}


def module_for(sid):
    for m in MODULES:
        M = importlib.import_module('art92_cr4_' + m)
        if sid in getattr(M, 'SPECIES', {}): return M
    raise KeyError(sid)


def build(job):
    """One species: its sheets (and sized sheets), checks and previews. Returns (id, data file, box, report lines, counts)."""
    sid, sized, preview = job
    M = module_for(sid); e, rel = species_entry(sid); S = int(e['size'])
    rows = M.rows(sid, 1.0); n_rows = len(rows)
    assert all(im.size == (S, S) for fr in rows for im in fr), sid
    assert n_rows == (1 if rel.endswith('enemies.json') else 5) and all(len(fr) == 15 for fr in rows), (sid, n_rows)
    box = side_box(rows)
    assemble(rows, S).save(P('assets/creatures/%s.png' % sid))
    reps = check_frames(sid, rows); lines = [report_line(r) for r in reps]; counts = {'1x': (sum(r['pass'] for r in reps), len(reps))}
    edges = edge_frames(rows)
    if sized and S < 96:
        os.makedirs(P('assets/creatures/sized'), exist_ok=True)
        for name, k in SIZES.items():
            O = cell_size(S, k); rk = snap_floor(M.rows(sid, k), rows, S, O)       # 0.92.0 (cr4): grounded frames stay on the ground at every size
            assert all(im.size == (O, O) for fr in rk for im in fr), (sid, name)
            assemble(rk, O).save(P('assets/creatures/sized/%s_%s.png' % (sid, name)))
            rr = check_frames(sid, rk, '_' + name); lines += [report_line(r) for r in rr]; counts[name] = (sum(r['pass'] for r in rr), len(rr))
            edges += [('%s' % name,) + e_ for e_ in edge_frames(rk)]
    if preview: previews(sid, rows, S, rel, e)
    return sid, rel, box, lines, counts, edges


def previews(sid, rows, S, rel, e):
    """4x contact sheet of every frame and form (2x for the 96 px bosses), on the zone's own ground colour; before | after of the frames
    the game shows most, and of each form."""
    os.makedirs(os.path.join(PREVIEW, 'contact'), exist_ok=True); os.makedirs(os.path.join(PREVIEW, 'cmp'), exist_ok=True)
    bgc = PAL.col(*ZONE.get(e.get('biome', 'boss'), ZONE['boss']))
    names = ['%s ' % (n or 'common') for n in (e.get('variants') or [''])] if len(rows) > 1 else ['']
    items = [('%s%s' % (names[r], FRAME_NAMES[i]), im) for r, fr in enumerate(rows) for i, im in enumerate(fr)]
    sc = 4 if S <= 64 else 2; cols = 15 if S <= 32 else (10 if S <= 48 else (8 if S <= 64 else 8))
    sheet(items, os.path.join(PREVIEW, 'contact', '%s_%dx.png' % (sid, sc)), scale=sc, cols=cols, bg=bgc, title='%s: every frame of every form, %dx' % (sid, sc))
    old_p = os.path.join(BASE, 'assets/creatures/%s.png' % sid)
    if not os.path.exists(old_p): return
    old = Image.open(old_p).convert('RGBA')
    def fr(img, r, f): return img.crop((f * S, r * S, f * S + S, r * S + S))
    pick = [(0, 0, 'idle'), (0, 2, 'walk'), (0, 6, 'wind-up'), (0, 7, 'strike'), (0, 8, 'hurt'), (0, 11, 'toward'), (0, 13, 'away')]
    if len(rows) > 1: pick += [(r, 0, (e['variants'][r] or 'common')) for r in range(1, len(rows))]
    sys.path.insert(0, '/home/claude/ag/art'); import compare_pilot as cp
    new = assemble(rows, S)
    its = [(lab, fr(old, r, f), fr(new, r, f)) for r, f, lab in pick]
    cp.pairs_sheet(its, sc, 4 if S <= 48 else 3, '%s, %dx: before (0.91) | after (0.92)' % (sid, sc), os.path.join(PREVIEW, 'cmp', '%s.png' % sid), bg=bgc)


def main(argv):
    sized = '--no-sized' not in argv; preview = '--no-preview' not in argv; jobs = 1
    if '--jobs' in argv: jobs = int(argv[argv.index('--jobs') + 1])
    ids = [a for a in argv if a in ALL] or ALL
    work = [(sid, sized, preview) for sid in ids]
    if jobs > 1:
        with multiprocessing.Pool(jobs) as pool: out = pool.map(build, work, chunksize=1)
    else: out = [build(w) for w in work]
    os.makedirs(PREVIEW, exist_ok=True); log = []
    for sid, rel, box, lines, counts, edges in out:                  # data files: one writer, only these ids' "box"
        update_data(rel, sid, box)
        msg = '%-20s box %-18s field k %-5s %s%s' % (sid, box, ('%.2f' % field_k(box)), '  '.join('%s %d/%d' % (k, a, b) for k, (a, b) in counts.items()),
                                                    ('  EDGE %s' % edges[:4]) if edges else '')
        print(msg); log.append(msg); log += ['    ' + NOTES.get(sid, '')] + ['    ' + l for l in lines if 'FAIL' in l]
    tot = {}
    for *_, counts, _e in out:
        for k, (a, b) in counts.items(): tot.setdefault(k, [0, 0]); tot[k][0] += a; tot[k][1] += b
    summ = 'TOTAL ' + '  '.join('%s %d/%d' % (k, a, b) for k, (a, b) in tot.items()); print(summ); log.append(summ)
    if not [a for a in argv if a in ALL]: open(os.path.join(PREVIEW, 'checks_cr4.txt'), 'w').write('\n'.join(log) + '\n')


if __name__ == '__main__':
    main(sys.argv[1:])
