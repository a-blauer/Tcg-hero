"""Monsters: the things on each island that are not folk at all. Drawn with the same body plans as the creatures, but built to
look like what hunts them: dark hides, hot eyes, spikes and teeth. One row of 15 frames each, appended to data/enemies.json."""
import json, os
import numpy as np
from forge import *
from facing import face_view
from plans import draw
OUT = '../assets/creatures'
FRAMES = (('idle', 0), ('idle', .5), ('walk', 0), ('walk', .25), ('walk', .5), ('walk', .75), ('wind', 0), ('strike', 0), ('hurt', 0), ('wind2', 0), ('strike2', 0))
B = dict
def m(id, name, biome, plan, size, tier, attack, element, blurb, P, **pal): return dict(id=id, name=name, biome=biome, plan=plan, size=size, tier=tier, attack=attack, element=element, blurb=blurb, P=P, pal=pal)
M = [
 m('foe_mauler', 'Hedge Mauler', 'meadow', 'quad', 48, 2, 'charge', 'earth', "A vicious boar that digs up burrows.",
   B(bl=12, bh=8.5, leg=5.5, lt=2.2, neck=3, neck_ang=8, head=6.5, snout=4.5, snout_h=.62, tusk=True, ears='point', ear=3, tail='whip', tail_sz=4, back='spikes', back_sz=5, feet='hoof', eye='angry'),
   body='#3a3440', belly='#5a4a52', acc='#e8dcc0', feat='#8a2a2a', pat='#22202a'),
 m('foe_hornet', 'Blight Hornet', 'meadow', 'bug', 32, 1, 'sting', 'nature', "Lays its eggs in other creatures.",
   B(al=8, ah=6, head=3.5, snout=0, pattern='bands', wings='bug', wing=10, leg=5, eye='angry'), body='#2a2428', belly='#c8a030', acc='#d8d0c0', feat='#c0392b', pat='#c8a030'),
 m('foe_lurker', 'Web Lurker', 'forest', 'bug', 48, 2, 'leap', 'shadow', "Drops from the trees onto its prey.",
   B(al=10, ah=7.5, head=4, snout=0, back='spikes', back_sz=4, leg=9, antenna=False, eye='angry', pattern='spots'), body='#3a2a4a', belly='#5a4868', acc='#c0392b', feat='#8a5ac8', pat='#c0392b'),
 m('foe_stump', 'Rot Stump', 'forest', 'shroom', 48, 2, 'slam', 'nature', "A rotten stump with something living inside.",
   B(style='stump', sw=6, sh=9, cap=7, mouth=True, arms=True, eye='angry', scale=1.25), body='#4a3a2a', belly='#2a2018', acc='#8ac84a', feat='#ffb040', pat='#2a2018'),
 m('foe_dunestalker', 'Dune Stalker', 'desert', 'serpent', 48, 2, 'spit', 'fire', "Hides under the sand with only its eyes showing.",
   B(hood=True, eye='slit', head=5, snout=3, pattern='bands', fang=True, back='spikes', back_sz=3), body='#5a3a2a', belly='#c89860', acc='#ffffff', feat='#c0392b', pat='#2a1a18'),
 m('foe_scarab', 'Carrion Scarab', 'desert', 'bug', 32, 1, 'bite', 'earth', "Rolls its leftovers into balls.",
   B(al=8, ah=7, head=3.5, snout=0, horns='single', horn=4, horn_pair=False, antenna=False, leg=5, eye='angry'), body='#1e2a3a', belly='#3a4a5a', acc='#e8b230', feat='#3a8ac8', pat='#e8b230'),
 m('foe_yeti', 'Snow Yeti', 'tundra', 'biped', 64, 3, 'slam', 'frost', "Buries its kills in the snow.",
   B(lean=12, tw=10, th=11, leg=8, lt=2.6, head=6.5, snout=2, tail='none', arm=9, claws=True, feet='claw', neck=2, neck_ang=70, eye='angry', horns='short', horn=4, fang=True, back='spikes', back_sz=4),
   body='#c8d8e8', belly='#8aa4c0', acc='#f4fcff', feat='#5ab0f0', pat='#8aa0b8'),
 m('foe_chillwraith', 'Chill Wraith', 'tundra', 'floater', 32, 1, 'spit', 'frost', "The ghost of something that froze.",
   B(style='wisp', r=7, tail='whip'), body='#a8d8f0', belly='#e8f8ff', acc='#2a3a6a', feat='#6ab8ff', pat='#5a8ac8'),
 m('foe_gulper', 'Bog Gulper', 'swamp', 'frog', 48, 2, 'leap', 'water', "Has a huge mouth and swallows prey whole.",
   B(head=7, throat=True, pattern='spots', toes=True, back='moss', eye='angry'), body='#3a3a4a', belly='#8a7a9a', acc='#c0392b', feat='#5a2a4a', pat='#c0392b'),
 m('foe_leech', 'Mire Leech', 'swamp', 'serpent', 32, 1, 'bite', 'water', "Finds warm prey by its heartbeat.",
   B(eye='angry', head=3.5, snout=1.5, pattern='bands', fang=True), body='#2a1e26', belly='#6a3a4a', acc='#ffffff', feat='#c0392b', pat='#6a2a3a'),
 m('foe_magmahound', 'Magma Hound', 'volcanic', 'quad', 48, 2, 'bite', 'fire', "Runs the lava fields in packs.",
   B(bl=11, bh=6.5, leg=8, lt=1.8, neck=4, neck_ang=25, head=5.5, snout=4.5, snout_taper=.6, ears='point', ear=5, tail='flame', tail_sz=8, back='spikes', back_sz=3.5, feet='claw', eye='angry', pattern='saddle'),
   body='#2a2028', belly='#ff8a2a', acc='#ffe08a', feat='#ff5a2a', pat='#ff5a2a', glow='#ffb040'),
 m('foe_slaggolem', 'Slag Golem', 'volcanic', 'golem', 64, 3, 'slam', 'fire', "A golem of volcanic rock.",
   B(tw=11, th=10, head=4.5, eye_col='#ffb030', crack='#ffb030', back='spikes', back_sz=4), body='#3a3038', belly='#5a4a52', acc='#ff8a2a', feat='#ff8a2a', pat='#1e181e'),
 m('foe_shardstalker', 'Shard Stalker', 'crystal', 'crab', 48, 2, 'sting', 'crystal', "Covered in the crystals of its prey.",
   B(back='crystal', back_sz=6, claw_r=1.7, eye='angry'), body='#3a2a5a', belly='#6a5a8a', acc='#8af0ff', feat='#c88aff', pat='#22183a'),
 m('foe_prismeye', 'Prism Eye', 'crystal', 'floater', 48, 2, 'volley', 'crystal', "Watches for a while, then attacks.",
   B(style='eye', cyclops=True, r=9, wing=0, tail='whip', horns='short', horn=3), body='#5a3a8a', belly='#8a6ac8', acc='#8af0ff', feat='#3a2a5a', pat='#22183a'),
 m('foe_snapper', 'Reef Snapper', 'coast', 'crab', 48, 2, 'slam', 'water', "Snaps at anything left on the beach.",
   B(back='spikes', back_sz=5, claw_r=1.9, eye='angry'), body='#8a2a2a', belly='#c86a4a', acc='#f0e0c0', feat='#5a1a22', pat='#5a1a22'),
 m('foe_brineeel', 'Brine Eel', 'coast', 'serpent', 48, 2, 'charge', 'storm', "Crawls up the beach at night.",
   B(eye='angry', head=5, snout=4, pattern='none', fang=True, back='fins', back_sz=4, ears='fin', ear=4), body='#1e3a4a', belly='#8ac8d8', acc='#f8e060', feat='#f8e060', pat='#122630'),
 m('foe_gourd', 'Gourd Fiend', 'autumn', 'blob', 48, 2, 'leap', 'nature', "A grinning pumpkin monster.",
   B(r=10, tall=.85, horns='short', horn=3, mouth=True, eye='angry'), body='#d8762a', belly='#8a3a1a', acc='#ffe08a', feat='#4a6a2a', pat='#ffe08a'),
 m('foe_murdercrow', 'Murder Crow', 'autumn', 'bird', 32, 1, 'bite', 'shadow', "Dangerous in a flock.",
   B(bl=8, bh=6, leg=4, head=4.5, snout=1.5, beak=True, wing=9, tail='fan', tail_sz=5, eye='angry', tilt=-8), body='#221e2a', belly='#3a3448', acc='#c8a030', feat='#16121c', pat='#c0392b'),
 m('foe_sporehulk', 'Spore Hulk', 'fungal', 'shroom', 64, 3, 'burst', 'nature', "A whole fungus colony that walks as one.",
   B(style='cap', sw=8, sh=12, cap=13, mouth=True, arms=True, eye='angry', scale=1.3), body='#7a2a3a', belly='#5a4a5a', acc='#8af0d0', feat='#8af0d0', pat='#e8c8a0'),
 m('foe_moldcrawler', 'Mold Crawler', 'fungal', 'bug', 32, 1, 'sting', 'shadow', "A creature taken over by mold.",
   B(al=9, ah=6, head=3.5, snout=0, pattern='spots', leg=6, back='spikes', back_sz=2.5, eye='angry', scale=1.25), body='#33402a', belly='#5a6a48', acc='#8af0d0', feat='#c8f0a0', pat='#c8f0a0'),
 m('foe_dusthyena', 'Dust Hyena', 'steppe', 'quad', 48, 2, 'bite', 'earth', "Raids nests.",
   B(bl=11, bh=7, leg=8, lt=1.8, neck=4.5, neck_ang=35, head=5.5, snout=4, ears='round', ear=4, tail='tuft', tail_sz=5, back='mane', back_sz=4, feet='claw', eye='angry', pattern='spots', chest=True),
   body='#8a7450', belly='#c8b488', acc='#f0e8d0', feat='#3a2a22', pat='#3a2a22'),
 m('foe_vulture', 'Bone Vulture', 'steppe', 'bird', 48, 2, 'leap', 'storm', "Does not always wait for its prey to die.",
   B(bl=9, bh=7, leg=5, head=4, snout=2, beak=True, wing=13, tail='fan', tail_sz=6, breast=True, eye='angry', tilt=-12), body='#3a3038', belly='#c8bca0', acc='#c89860', feat='#241c22', pat='#1e181e'),
 m('foe_bonehound', 'Bone Hound', 'barrens', 'quad', 48, 2, 'charge', 'shadow', "A skeleton dog that still fetches.",
   B(bl=11, bh=6, leg=8.5, lt=1.5, neck=4, neck_ang=25, head=5.5, snout=4.5, snout_taper=.6, ears='point', ear=4, tail='whip', tail_sz=7, feet='claw', eye='angry', pattern='bands', back='spikes', back_sz=3),
   body='#e8e0c8', belly='#c8bca0', acc='#f6f0e0', feat='#8af0ff', pat='#5a4a52'),
 m('foe_gravewisp', 'Grave Wisp', 'barrens', 'floater', 32, 1, 'burst', 'shadow', "A false light over the dunes.",
   B(style='wisp', r=7, tail='whip'), body='#8af0d0', belly='#e8fff8', acc='#1e2a3a', feat='#5ac8b0', pat='#3a8a7a'),
]
HPT = {1: 44, 2: 74, 3: 128}; ATKT = {1: 9, 2: 12, 3: 15}
SPD = dict(quad=54, biped=44, bird=58, serpent=46, blob=38, bug=52, crab=42, floater=46, frog=44, golem=30, shroom=32, seal=30)
DROPS = dict(quad=['hide', 'meat'], biped=['hide', 'meat'], bird=['feather', 'meat'], serpent=['scale', 'meat'], blob=['gel'], bug=['shell'], crab=['shell', 'meat'], floater=['gel', 'dust'], frog=['gel', 'meat'], golem=['stone', 'ore'], shroom=['fiber', 'dust'])
from sculpt import Model, Pose, render
from models import MODELS
OLDH = {e['id']: e['box'][3] for e in json.load(open('../data/enemies.json'))}                # how tall each stood before: the sculpted one stands as tall
if os.path.exists('foe_heights.json'): OLDH.update(json.load(open('foe_heights.json')))
SPOSE = [dict(), dict(breath=1), dict(t=0), dict(t=.25), dict(t=.5), dict(t=.75), dict(lunge=-.5), dict(lunge=1), dict(hurt=True), dict(lunge=-1), dict(lunge=.45)]
def sculpted(s, pal):
    """The 15 frames of a sculpted monster: the same eleven poses from the side, then two steps toward us and two away."""
    build = MODELS[s['id']]; Z = s['size']; want = OLDH.get(s['id']) or Z * .6
    def rend(pk, W, H, sc, turn, origin=None):
        m_ = Model(pal); build(m_, Pose(lod=0, **pk)); return render(m_, W, H, sc, turn, 0, origin, 0, shut=bool(pk.get('hurt')))[0]
    im = rend({}, 640, 640, 4.0, 0, origin=(320, 600)); b_ = im.getbbox(); sc = want / ((b_[3] - b_[1] - 2) / 4.0)
    for _ in range(2): im = rend({}, Z * 3, Z * 3, sc, 0, origin=(Z * 1.5, Z * 3 - 4)); b_ = im.getbbox(); sc *= want / float(b_[3] - b_[1])
    sc0 = sc
    while True:
        fr = [rend(pk, Z, Z, sc, 0) for pk in SPOSE] + [rend(dict(t=0), Z, Z, sc, 90), rend(dict(t=.5), Z, Z, sc, 90), rend(dict(t=0), Z, Z, sc, -90), rend(dict(t=.5), Z, Z, sc, -90)]
        clip = False
        for im in fr:
            a = np.array(im)[..., 3]
            if a[0].any() or a[-1].any() or a[:, 0].any() or a[:, -1].any(): clip = True
        if not clip or sc < sc0 * .6: break
        sc *= .94
    if clip: print('CLIPPED', s['id'])
    if sc < sc0 * .9: print('SHRUNK', s['id'], round(sc / sc0, 2))
    return fr
data = [e for e in json.load(open('../data/enemies.json')) if e['plan'] == 'humanoid']; bad = 0; tiles = []
for s in M:
    P = dict(s['P']); pal = dict(s['pal']); pal.setdefault('glow', pal['acc']); pal.setdefault('hoof', '#3a3038'); sc = P.get('scale', 1.0)
    while s['id'] not in MODELS:
        P['scale'] = sc; fr = []; clip = False; print_once = None
        for kind, t in FRAMES:
            im = draw(s['plan'], s['size'], pal, P, kind, t); fr.append(im); a = np.array(im)[..., 3]
            if a[0].any() or a[:, 0].any() or a[:, -1].any() or (a[-1].any() and s['plan'] != 'shroom'): clip = True      # the mushroom plan stands on the last row by design
        if not clip or sc < .6: break
        sc *= .94
    if s['id'] in MODELS: fr = sculpted(s, pal)
    else:
        for bv, tt in ((False, 0.0), (False, .5), (True, 0.0), (True, .5)): fr.append(face_view(s['plan'], s['size'], pal, P, bv, tt, fr[0]))
    if s['id'] == 'foe_gourd' and s['id'] not in MODELS:
        fr = [im.copy() for im in fr]
        for fi, im in enumerate(fr):
            if fi >= 13: continue                                    # nothing carved on the back
            px = im.load(); a = np.array(im)[..., 3]; ys, xs = np.where(a > 0); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); w = x1 - x0; h = y1 - y0
            glow = (255, 224, 138, 255); dark = (90, 42, 16, 255); body = set()
            for fx in ((.3, .5, .7) if fi < 11 else (.2, .35, .65, .8)):  # ribs
                for y in range(y0 + 3, y1 - 1):
                    x = int(x0 + w * fx)
                    if px[x, y][3] and px[x, y][0] > 150: r, g, b, _ = px[x, y]; px[x, y] = (int(r * .8), int(g * .74), int(b * .7), 255)
            eyes = ((.58, .42), (.82, .42)) if fi < 11 else ((.3, .42), (.68, .42))
            for ex, ey in eyes:
                cx = int(x0 + w * ex); cy = int(y0 + h * ey)
                for dy in range(3):
                    for dx in range(-dy, dy + 1):
                        if px[cx + dx, cy + dy][3]: px[cx + dx, cy + dy] = glow
                if px[cx, cy - 1][3]: px[cx, cy - 1] = dark
            mx0, mx1 = ((.52, .92) if fi < 11 else (.24, .76)); my = int(y0 + h * .72)
            for i, x in enumerate(range(int(x0 + w * mx0), int(x0 + w * mx1))):
                yy = my + (i % 2)
                if px[x, yy][3]: px[x, yy] = glow
                if px[x, yy + 1][3] and i % 2 == 0: px[x, yy + 1] = glow
                if px[x, my - 1][3] and px[x, my - 1] != glow: px[x, my - 1] = dark
    for im in fr:
        if components(im) != 1: bad += 1; print('FLOATING PIECE', s['id'], fr.index(im))
    sh = sheet(fr); sh.save(f"{OUT}/{s['id']}.png"); zz = s['size']; ub = [zz, zz, 0, 0]
    for f_ in range(6):
        a_ = np.array(sh.crop((f_ * zz, 0, f_ * zz + zz, zz)))[..., 3]; ys_, xs_ = np.where(a_ > 0)
        ub = [min(ub[0], int(xs_.min())), min(ub[1], int(ys_.min())), max(ub[2], int(xs_.max()) + 1), max(ub[3], int(ys_.max()) + 1)]
    t = s['tier']
    data.append(dict(id=s['id'], name=s['name'], biome=s['biome'], plan=s['plan'], size=zz, tier=t, temper='hostile', attack=s['attack'], element=s['element'], ability='', blurb=s['blurb'], variants=['', '', '', '', ''],
                     hp=HPT[t], atk=ATKT[t], spd=SPD[s['plan']], value=0, drops=DROPS[s['plan']], flying=s['plan'] == 'floater', boss=False, box=[ub[0], ub[1], ub[2] - ub[0], ub[3] - ub[1]], enemy=True))
    tiles.append(sh.crop((0, 0, zz * 8, zz)))
json.dump(data, open('../data/enemies.json', 'w'), indent=1)
W = max(t.width for t in tiles); big = Image.new('RGBA', (W * 2 + 8, sum(max(tiles[i].height, tiles[i + 1].height) + 4 for i in range(0, len(tiles), 2))), (86, 120, 70, 255)); y = 0
for i in range(0, len(tiles), 2):
    h = max(tiles[i].height, tiles[i + 1].height)
    big.paste(tiles[i], (0, y + h - tiles[i].height), tiles[i]); big.paste(tiles[i + 1], (W + 8, y + h - tiles[i + 1].height), tiles[i + 1]); y += h + 4
big.resize((big.width * 2, big.height * 2), Image.NEAREST).save('/tmp/monsters.png'); print(len(M), 'monsters;', len(data), 'enemies in all; floating pieces:', bad)
