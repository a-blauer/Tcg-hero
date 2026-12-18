# 0.92.0 (cr2): installs the Tidelands' creatures, enemies and bosses (the Saltwind Coast, Mirefen, Sporehollow) drawn by the
# art92_cr2_*.py rigs. For each of these ids:
#   assets/creatures/<id>.png                      the world sheet: 15 frames a row (0-1 idle, 2-5 walk, 6 wind-up, 7 strike, 8 hurt,
#                                                  9 deep wind-up, 10 follow-through, 11-12 toward you, 13-14 away), one row per form
#                                                  (five for a creature, in data's "variants" order; one for an enemy); frame size and
#                                                  "size" unchanged, feet on row S - 3, side frames facing right
#   assets/creatures/sized/<id>_<giant|runt|alpha>.png
#                                                  the same frames drawn again at 1.3, 0.78 and 1.755 times the size (a giant, a runt, a
#                                                  giant made an alpha boss), so Creature never scales a sprite (creature.gd sheet_for,
#                                                  the region 1 helper's code); not for the 96 px bosses, which are never scaled
#   data/creatures.json / data/enemies.json        only "box" of these ids: the union of what frames 0-5 draw over all forms
# Previews (PREVIEW_CR2, default /tmp/peek_cr2/sheets): contact/<id>_4x.png (every frame of every form, 4x), cmp/<id>_4x.png (before |
# after against BASE_CR2, default /home/claude/ag/base93/tcg-tamer), checks_cr2.txt (report() of every frame, every size), anatomy_cr2.txt.
# Run from art_src:  python3 art92_cr2_creatures.py [ids...] [--no-sized] [--no-preview] [--jobs N]
# The six cave species (CAVE, art92_cr2_cave.py) are drawn only when asked for by id or with --cave: the region 4 helper (cr4) drew
# the cave and ruin species for this round, so by default this installer leaves those sheets alone.
import importlib, math, multiprocessing, sys
import numpy as np
from art92_cr2_rig import *

MODULES = ['slimes', 'frogs', 'shore', 'birds', 'reptiles', 'serpents', 'jellies', 'shrooms', 'beasts', 'folk', 'cave']
CREATURES = ['bog_toad', 'mire_slime', 'reed_heron', 'marsh_snapper', 'mud_eel', 'lantern_jelly', 'bloom_shambler', 'fen_croc',
             'tide_crab', 'salt_gull', 'shore_seal', 'reef_jelly', 'tidepool_snail', 'surf_otter', 'sea_serpent', 'harbor_pelican',
             'glow_capling', 'spore_slime', 'mycelid', 'puff_moth', 'rot_toad', 'stalker_spider', 'shelf_tortoise', 'elder_morel']
ENEMIES = ['foe_deckhand', 'foe_harpooner', 'foe_reef_captain', 'foe_snapper', 'foe_brineeel',
           'foe_lizard', 'foe_bogwitch', 'foe_mire_seer', 'foe_leech', 'foe_gulper',
           'foe_rotter', 'foe_sporepriest', 'foe_mold_mother', 'foe_moldcrawler', 'foe_sporehulk']
BOSSES = ['boss_coast', 'boss_swamp', 'boss_fungal']
# the vermin of the deep: cave species that come up into every dungeon's dens (the Mycelium Deeps among them); an alternative to cr4's
CAVE = ['cave_bat', 'ore_crawler', 'blind_newt', 'stalag_crab', 'gloom_slime', 'tunnel_worm']
ALL = CREATURES + ENEMIES + BOSSES
BASE = os.environ.get('BASE_CR2', '/home/claude/ag/base93/tcg-tamer')

# what was checked frame by frame on the 4x contact sheets (anatomy, every frame and form)
NOTES = {
    'bog_toad': 'toad: squat, no neck, head propped higher than the rump; one eye bump with a gold ring round a dark bar; long mouth line; pale throat (swells in idle 2) and belly; fore leg planted in front, hind leg folded (thigh to the knee by the belly, shin back, long foot forward); four legs every frame (far pair darker); hop: gather, push off, in the air with the legs trailing, land front first; nothing below row 45',
    'mire_slime': 'mud slime: one dome with a slumped lump at its back, darker wet mud at the foot, two pale eyes with pupils and a mouth on its front, a broken reed rooted in its crown (its own dark line, bent where it snapped); hop squashes and stretches as drawn frames',
    'reed_heron': 'heron: small body high on two very long legs, each bending BACK at the ankle, toes forward and back; S neck (pale), small head, long yellow dagger bill, dark stripe through the eye and a thin plume off the back of the head; wings folded with dark tips; the stab throws the neck out',
    'marsh_snapper': 'snapping turtle: low rough shell with three ridges of knobs (top row proud, side row on the flank), big hooked head on a thick wrinkled neck, four stout legs with pale claws (far pair darker), long tail with knobs; head shoots out with the jaws open in the strike, pulls in when hurt',
    'mud_eel': 'eel: one long body lying in bends, thickest behind the head and tapering, smooth tube light with a pale belly, a low fin ribbon along the back, a small fin behind the head, green dots down the flank, blunt head raised a little; slither = the bends travel; rears and opens its mouth to strike',
    'lantern_jelly': 'jellyfish: umbrella bell with a pale frilled rim, the yellow lantern glowing low in it and showing below, four short frilly arms round it, eight thin tentacles from the rim (all rooted), two eyes; floats (nothing below row 45); the bell pulses',
    'bloom_shambler': 'walking flower: green stalk body on two root legs with splayed rootlets, two hanging leaf arms with a midrib, a pink bloom of eight petals round a yellow centre with the face (seen at an angle side on, round from the front, sepals from behind)',
    'fen_croc': 'crocodile: long and low, four short splayed legs with claws (far pair darker), long flat snout twice the skull with teeth along the jaw, eye in a bump on top of the head, nostril bump at the tip, square plates along the back, tail as long as the body with upright plates; the jaws gape in the strike',
    'tide_crab': 'crab, drawn facing us (it walks sideways): flat wide shell with a pale underside, two eyes on stalks, two claws of one size in front (pincers open in the wind-ups, one snapped out to the side in the strike), eight thin legs fanned four a side, the back pairs higher and wider; scuttle alternates two sets of legs',
    'salt_gull': 'gull: level plump body, short neck, round white head, yellow hooked bill with a red spot, grey folded wing with long black tips crossed over a short tail, two short yellow legs with webbed feet; head bobs as it walks; pecks with the bill open; wings flare when hurt',
    'shore_seal': 'seal: smooth torpedo body lying on its belly, head and tail lifted like a banana, pale belly, darker spots, small round head with no ears, big dark eyes, whiskers; a fore flipper pressed down at the chest, hind flippers together at the tail; humps along (front up, hump, rear up); rears and slaps',
    'reef_jelly': 'jelly: tall thimble bell (pink, spotted), two pale frilly ribbons and four dark tentacles hanging from it, all rooted, two eyes; small at 32 px, so fewer ribbons and tentacles than the reference to keep each one readable',
    'tidepool_snail': 'sea snail: a soft foot along the ground tapering behind, rising at the front into a head with two long eye-stalks (an eye at each tip) and two short feelers; one spiral shell with a teal band coiling into a dark centre, its opening low at the front; the foot ripples as it creeps; pulls in when hurt (shell seated on the foot in every view)',
    'surf_otter': 'otter: long low sausage body with the back arched, four short legs (far pair darker), thick tapering tail, round flat-topped head with tiny ears set low, pale face, throat and chest, dark button nose, whiskers',
    'sea_serpent': 'sea serpent: the hind part in a coil on the ground (far half behind, near half in front of the neck root), the front rearing in a tall curve, the pale belly on the front of the neck, a gold fin-sail down the back of the neck with darker spines, gold ear-fins, long jaw with teeth when open, two whiskers, a fluked tail out of the coil',
    'harbor_pelican': 'pelican: heavy white body on two short orange legs with big webbed feet, S neck folded back, an enormous orange bill longer than head and neck with the deep pouch under it, hooked tip, wings folded with dark tips; draws its head back with the pouch full, then throws the fish up',
    'glow_capling': 'mushroom: stout pale stem body with the face on it, two stubby legs, short arms, broad teal cap with pale glowing spots and pale gills, a glowing bulb on a thin stalk hanging from the front of the cap (rooted in it)',
    'spore_slime': 'slime: violet dome, a darker core low at the back, two eyes and a mouth on the front, three small mushrooms rooted in its crown (the middle tallest, caps clear of one another and above the eyes), two pale spores on its flanks',
    'mycelid': 'fungus figure: too thin, too long in the arm; two long legs, a narrow body ribbed like rope, arms to the knees ending in three root-fingers, a broad violet bracket cap tilted forward like a hat with pale gills, two dim eyes in its shadow, little brackets on one shoulder; stoops',
    'puff_moth': 'moth on the wing, hovering low: round downy body (head, thorax, abdomen), two short feathery antennae, legs tucked; side on, far wings (darker) and near wings as broad rounded fans rooted on the thorax with a green band, beating up and down; from the front, the wings spread in a V',
    'rot_toad': 'Veil Toad: the bog toad rig, violet, teal-glowing warts, a pale scalloped skirt of skin hanging round its body (scallops at the hem, a hole of lace in each), two mushrooms rooted on its back; spits with its head up and mouth wide',
    'stalker_spider': 'spider: small front part carrying the head and all eight legs (far four darker), each rising to a high knee and down, the front pair forward, the back pair back; big round teal abdomen like a mushroom cap with pale gill lines round its lower half; two big eyes and two small, two fangs down',
    'shelf_tortoise': 'tortoise: high domed bark-brown shell with furrows and a rim, a cap of moss on top, red bracket fungus shelves with pale rims jutting from its flank in tiers, four thick straight legs with blunt claws, blunt head on a wrinkled neck, short tail',
    'elder_morel': 'morel: thick pale wrinkled stem on four stubby root-feet, a face on the stem (two eyes, a dark mouth), two long thin root arms with three rootlets, a tall violet cone of a cap honeycombed with dark pits, some glowing; small mushrooms rooted at its foot',
    'foe_deckhand': 'Goblin Pirate: reef-teal goblin (long ears, hooked nose, never a human), red bandana with its knot tails, white shirt, blue trousers, belt, cutlass with a knuckle guard',
    'foe_harpooner': 'Goblin Harpooner: teal goblin, bare-chested, straw hat with a brim, red neckerchief, barbed harpoon with a coil of line at the butt (thrown in the strike)',
    'foe_reef_captain': 'Hobgoblin Reef Captain: a head taller, tusked, black tricorn edged gold, long red coat with gold down the front, white shirt, black breeches and boots, navy cape, cutlass',
    'foe_snapper': 'Reef Snapper: crab facing us, a row of blunt spines on the shell front, eight legs, eyes on stalks, a small neat left claw and an enormous right one (club of a palm as long as the shell, hooked upper finger, thick lower one, pale tips) carried raised and brought down like a hammer',
    'foe_brineeel': 'Brine Eel: navy moray, hind part in a loose coil, front reared and leaning forward, a yellow fin ribbon down its back, yellow portholes down its side, blunt heavy-jawed head with the lower jaw jutting, needle teeth when it gapes',
    'foe_lizard': 'Mire Lizard (lizard folk, not a goblin and never a human): upright lizard, long snout, eye at the side of the head, no ears, yellow crest of spines brow to nape, leather vest and belt, three-toed feet, long tail to the ground, reed spear',
    'foe_bogwitch': 'Goblin Bog Witch: olive goblin, black pointed hat bent at the tip, dark green robe with a green hem, staff with a green-lit orb',
    'foe_mire_seer': 'Mire Seer: older, bigger lizard folk, teal, tall crest of yellow spines, purple robe with a gold hem, long tail, staff with a glowing teal stone',
    'foe_leech': 'Mire Leech: no limbs, no eyes; a fat ringed body nearly black with a red stripe down its side, flat pale underside; hind sucker planted, the body looping like an inchworm; front end a round red mouth ringed with tiny white teeth',
    'foe_gulper': 'Bog Gulper: toad that is all mouth: a flat lid of an upper jaw with two small eyes on top, a deep pale sack of a lower jaw, dark red inside with a tongue and blunt teeth on both rims, red warts on slate skin, fore legs braced, hind legs folded; leaps with the jaws wide',
    'foe_rotter': 'Spore Goblin: pale goblin with a red mushroom cap grown over its head (spotted, gills under the rim), purple shirt, belt, club',
    'foe_sporepriest': 'Spore Shaman: lilac goblin under a broad violet cap, purple robe with a teal hem, staff with a teal orb',
    'foe_mold_mother': 'Mold Mother: the oldest spore goblin, pale, a gold cap, black robe with a gold hem, a wine cape, teal paint, staff with a teal orb',
    'foe_moldcrawler': 'Mold Crawler: dead ant: head, thin waist, thorax, round abdomen; six thin legs from the thorax bent sharply up at the knee; two jaws, a bent antenna; pale green mold lumps on the back; five thin stalks up out of it with glowing knobs, the tallest from the back of the head',
    'foe_sporehulk': 'Spore Hulk: a giant of mushrooms: fat pale ribbed stem body on two stump legs, a wide dark red spotted cap over its shoulders with gills under it and two glowing eyes in its shadow, three pale chimneys on the cap, a small cap on the shoulder, huge fused-stem arms ending in mushroom-cap fists, little caps down its back',
    'boss_coast': 'The Tide Mother: nautilus shell on edge, cream with rust tiger stripes fanning over the top and back, a dark spiral groove into the centre, barnacles and pink coral on the crown; spotted hood over the opening; soft head with a huge gold-ringed pale eye with a slot pupil; eight arms (far ones darker) thick at the root, paler underneath, curling at the tips; five pearls cradled in her arms (touching them: she hovers); the wind-ups raise two arms high (telegraph), the strike brings them down in front',
    'boss_swamp': 'Old Snapjaw: alligator snapping turtle: broad low dark shell with a brim and three keels of pyramids, moss on top, three reeds with cat-tails rooted in it, orange bracket toadstools on the flank; huge wedge head, upper jaw hooked, pale mouth with a pink worm lure; small yellow eyes ringed with spikes; four thick bowed legs with four long pale claws; thick tail with a saw ridge; the wind-ups rear the head up with the jaws gaping on the lure (telegraph), the strike lunges, the follow-through snaps shut',
    'cave_bat': 'bat on the wing (the game holds it up): small furry body, pug face with a nose-leaf, two tall ears, a tiny eye, a fang; each wing a skin of dark membrane on an arm and three finger bones from the wrist, scalloped between the finger tips, a thumb claw at the wrist; the far wing darker behind the body; feet tucked; from the front and behind both wings spread, the ears up',
    'ore_crawler': 'armoured crawler like a giant woodlouse: seven overlapping plates in a low arch with dark seams, a head shield with a red eye, two jointed feelers, two pale mandibles; seven thin legs a side (the far ones darker) in a ripple; two tail prongs; raw ore (copper, a glint of gold) grown between the plates; rears its front and jabs with the mandibles',
    'blind_newt': 'olm: long slender pale-pink body tapering to a thin tail with a fin above and below, a flat rounded head with no eyes, three feathery red gills behind the head (each with a frilled tip), four thin legs (darker than the body so they show) with tiny toes, the far pair darker; raises its head and opens its mouth to spit',
    'stalag_crab': 'crab facing us (it walks sideways) under a stalagmite: a lumpy spire of drip-stone with ragged rings rooted on the back of its shell, behind its eyes; two eyes on stalks, two stony claws with dark tips, eight thin legs four a side; at rest it crouches under its rock with the claws over its face',
    'gloom_slime': 'slime: a dark blue dome, a cut gem point-up in its middle seen through the skin with a glow round it (brighter in the wind-ups), two pale eyes and a mouth on its front; crystal shards burst out of its top in the strike',
    'tunnel_worm': 'giant ringed worm, thick as a barrel: lying in a low bend with the front third reared and bent forward, dark seams round it every few rings, a lighter girdle band round the neck, a paler belly; a blunt front end with a puckered slit that opens into a round red maw with a pale lip and a ring of teeth; no eyes; lunges with the maw wide; from the front the reared column shows the maw',
    'boss_fungal': 'The Elder Morel: thick pale wrinkled stalk breaking into seven sprawling roots (with little glowing mushrooms), an old sad face high on it (dark sunken hollows with a green light in each, heavy brows, a long nose, a down-turned mouth, a beard of pale locks), bracket fungi up both sides, two root arms ending in fists of three small mushrooms, a tall honeycombed violet cone of a cap with glowing pits; the wind-ups light many more pits (telegraph) and raise an arm',
}


def module_for(sid):
    for m in MODULES:
        M = importlib.import_module('art92_cr2_' + m)
        if sid in getattr(M, 'SPECIES', {}): return M
    raise KeyError(sid)


def save_if_changed(img, path):
    """Write a sheet only when its pixels changed, so a re-run leaves the files (and Godot's import of them) alone."""
    if os.path.exists(path):
        old = Image.open(path).convert('RGBA')
        if old.size == img.size and np.array_equal(np.array(old), np.array(img)): return False
    img.save(path); return True


def build(job):
    """One species: its sheets (and sized sheets), checks and previews. Returns (id, file, box, report lines, counts)."""
    sid, sized, preview = job
    M = module_for(sid); e, rel = species_entry(sid); S = int(e['size'])
    rows = M.rows(sid, 1.0); n_rows = len(rows)
    assert all(im.size == (S, S) for fr in rows for im in fr), sid
    assert n_rows == (1 if rel.endswith('enemies.json') else 5) and all(len(fr) == 15 for fr in rows), (sid, n_rows)
    box = used_box([im for fr in rows for im in fr[:6]])
    save_if_changed(assemble(rows, S), P('assets/creatures/%s.png' % sid))
    reps = check_frames(sid, rows); lines = [report_line(r) for r in reps]; counts = {'1x': (sum(r['pass'] for r in reps), len(reps))}
    clip = edge_clips(rows)
    if sized and S < 96:
        os.makedirs(P('assets/creatures/sized'), exist_ok=True)
        for name, k in SIZES.items():
            O = cell_size(S, k); rk = ground_snap(nudge(M.rows(sid, k)), rows, S, O, k)
            assert all(im.size == (O, O) for fr in rk for im in fr), (sid, name)
            save_if_changed(assemble(rk, O), P('assets/creatures/sized/%s_%s.png' % (sid, name)))
            rr = check_frames(sid, rk, '_' + name); lines += [report_line(r) for r in rr]; counts[name] = (sum(r['pass'] for r in rr), len(rr))
            clip += ['%s %s' % (name, c_) for c_ in edge_clips(rk)]
    if preview: previews(sid, rows, S, rel)
    return sid, rel, box, lines, counts, clip


def nudge(rows):
    """A sized frame keeps its 1 px outline even when the frame shrinks, so a lunge that stops a pixel short of the edge at 1x can touch it
    in a runt's frame: such a frame is moved a pixel or two away from that edge (sideways only, so the feet stay on their row)."""
    out = []
    for fr in rows:
        line = []
        for im in fr:
            a = np.array(im)[..., 3] > 0; xs = np.nonzero(a.any(0))[0]
            if len(xs):
                d = 0
                if xs.max() >= a.shape[1] - 1 and xs.min() >= 2: d = -min(2, xs.min() - 1, xs.max() - (a.shape[1] - 2))
                elif xs.min() <= 0 and xs.max() <= a.shape[1] - 3: d = min(2, (a.shape[1] - 2) - xs.max(), 1 - xs.min())
                if d:
                    n = Image.new('RGBA', im.size); n.alpha_composite(im, (d, 0)) if d > 0 else n.alpha_composite(im.crop((-d, 0, im.width, im.height)), (0, 0)); im = n
            line.append(im)
        out.append(line)
    return out


def ground_snap(rk, rows, S, O, k):
    """A sized frame stands where its 1x frame stands: where the 1x frame's lowest pixel is on the feet row (S - 3, or its outline on
    S - 2), the sized frame is moved down whole pixels until its lowest pixel reaches the feet row drawn at that size (a row of the 1x
    frame covers more than one row of a giant's, and a 1 px outline does not grow with it, so without this a giant's feet can hang a
    pixel above the ground). Frames off the ground at 1x (a hop, a flier) are left as drawn."""
    top = int(math.ceil(O - 2.5 - k)) if k > 1.0 else O - 3
    out = []
    for fr_k, fr in zip(rk, rows):
        line = []
        for im_k, im in zip(fr_k, fr):
            a1 = np.array(im)[..., 3] > 0; ak = np.array(im_k)[..., 3] > 0
            if a1.any() and ak.any():
                low1 = np.nonzero(a1.any(1))[0].max(); lowk = np.nonzero(ak.any(1))[0].max()
                if S - 3 <= low1 <= S - 2 and lowk < top:
                    n = Image.new('RGBA', im_k.size); n.alpha_composite(im_k.crop((0, 0, im_k.width, im_k.height - (top - lowk))), (0, top - lowk)); im_k = n
            line.append(im_k)
        out.append(line)
    return out


def edge_clips(rows):
    out = []
    for r, fr in enumerate(rows):
        for i, im in enumerate(fr):
            a = np.array(im)[..., 3] > 0
            if a[0].any() or a[:, 0].any() or a[:, -1].any() or a[-1].any(): out.append('row %d frame %d' % (r, i))
    return out


def previews(sid, rows, S, rel):
    """4x contact sheet of every frame and form on its zone's ground; 4x before | after of the frames the game shows most, and of each form."""
    os.makedirs(os.path.join(PREVIEW, 'contact'), exist_ok=True); os.makedirs(os.path.join(PREVIEW, 'cmp'), exist_ok=True)
    bgc = ground_col(sid); e = species_entry(sid)[0]
    names = ['' if len(rows) == 1 else '%s ' % (n or 'common') for n in (e.get('variants') or [''])]
    items = [('%s%s' % (names[r] if r < len(names) else '', FRAME_NAMES[i]), im) for r, fr in enumerate(rows) for i, im in enumerate(fr)]
    cols = 15 if S <= 32 else (10 if S <= 48 else (8 if S <= 64 else 5))
    sheet(items, os.path.join(PREVIEW, 'contact', '%s_4x.png' % sid), scale=4, cols=cols, bg=bgc, title='%s: every frame of every form, 4x' % sid)
    old_p = os.path.join(BASE, 'assets/creatures/%s.png' % sid)
    if not os.path.exists(old_p): return
    old = Image.open(old_p).convert('RGBA')
    def fr(img, r, f): return img.crop((f * S, r * S, f * S + S, r * S + S))
    pick = [(0, 0, 'idle'), (0, 2, 'walk'), (0, 6, 'wind-up'), (0, 7, 'strike'), (0, 8, 'hurt'), (0, 11, 'toward'), (0, 13, 'away')]
    if len(rows) > 1: pick += [(r, 0, (e['variants'][r] or 'common')) for r in range(1, len(rows))]
    sys.path.insert(0, '/home/claude/ag/art'); import compare_pilot as cp
    new = assemble(rows, S)
    its = [(lab, fr(old, r, f), fr(new, r, f)) for r, f, lab in pick]
    cp.pairs_sheet(its, 4 if S <= 64 else 2, 4 if S <= 48 else 3, '%s, %dx: before (0.91) | after (0.92)' % (sid, 4 if S <= 64 else 2), os.path.join(PREVIEW, 'cmp', '%s_4x.png' % sid), bg=bgc)


def main(argv):
    sized = '--no-sized' not in argv; preview = '--no-preview' not in argv; jobs = 1
    if '--jobs' in argv: jobs = int(argv[argv.index('--jobs') + 1])
    ids = [a for a in argv if a in ALL + CAVE] or (ALL + (CAVE if '--cave' in argv else []))
    work = [(sid, sized, preview) for sid in ids]
    if jobs > 1:
        with multiprocessing.Pool(jobs) as pool: out = pool.map(build, work, chunksize=1)
    else: out = [build(w) for w in work]
    out.sort(key=lambda o: (ALL + CAVE).index(o[0]))
    os.makedirs(PREVIEW, exist_ok=True); log = []
    for sid, rel, box, lines, counts, clip in out:                   # data files: one writer, only these ids' "box"
        update_data(rel, sid, box)
        msg = '%-20s box %-18s field k %-5s %s' % (sid, box, ('%.2f' % field_k(box)), '  '.join('%s %d/%d' % (k, a, b) for k, (a, b) in counts.items()))
        print(msg + ('  CLIPPED: ' + ', '.join(clip) if clip else '')); log.append(msg); log += ['    ' + NOTES.get(sid, '')] + ['    ' + l for l in lines if 'FAIL' in l] + (['    CLIPPED ' + c_ for c_ in clip])
    tot = {}
    for o in out:
        for k, (a, b) in o[4].items(): tot.setdefault(k, [0, 0]); tot[k][0] += a; tot[k][1] += b
    summ = 'report(): ' + ', '.join('%s %d of %d pass' % (k, a, b) for k, (a, b) in tot.items())
    print(summ); log.insert(0, summ)
    open(os.path.join(PREVIEW, 'checks_cr2.txt'), 'w').write('\n'.join(log) + '\n')
    open(os.path.join(PREVIEW, 'anatomy_cr2.txt'), 'w').write('\n'.join('%s: %s' % (k, NOTES[k]) for k in ids) + '\n')


if __name__ == '__main__':
    main(sys.argv[1:])
