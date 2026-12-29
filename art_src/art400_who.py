"""Who everybody in the game is: how they are built and what they wear and have on their heads (0.92.0 on; the drawing is art400_people.py's since 1.28.0).
How each of them looks up close is art360_named.py's."""
import random
from art92_common import PAL

# Every townsperson: build, outfit, hair, beard, hat, neck, old, and cols (material -> ramp). 'swap': which materials the game may swap
# for others of the same kind to vary a crowd (data/people.json); never skin or hair.
def F(build, outfit, hair, cols, **kw): return dict(build=build, outfit=outfit, hair=hair, cols=cols, arms=True, **kw)


# 0.92.0 (round 2): a face must stay apart from its hair under the night light map (src/lighting.gd NIGHT.city multiplies everything).
NIGHT_CITY = (0.25, 0.26, 0.41)
def _night_luma(ramp, tones):
    out = []
    for t in tones:
        c = PAL.col(ramp, min(t, len(PAL.ramp(ramp)) - 1))
        lin = [((v * k / 255.0 + 0.055) / 1.055) ** 2.4 if v * k / 255.0 > 0.04045 else v * k / 255.0 / 12.92 for v, k in zip(c[:3], NIGHT_CITY)]
        out.append(0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2])
    return sum(out) / len(out)
def night_apart(skin, hair):
    """True when a face (the skin's middle tones) and its hair (its lit tones) differ enough in value at night: two dark ones need more apart,
    since the dark features and the line between them vanish on dark colours; two light ones keep those and read anyway."""
    ls = _night_luma(skin, (2, 3)); lh = _night_luma(hair, (1, 2, 3)); k = max(ls, lh) / max(1e-6, min(ls, lh))
    return k >= (1.4 if max(ls, lh) < 0.012 else 1.15)
PEOPLE = {
 'villager_a': F('a', 'tunic', 'short', dict(skin='skin_3', hair='wood_dark', coat='reed', legs='cloth_brown', boot='leather', belt='bark', trim='brass', hat='straw', eye='cloth_brown'), hat='straw'),
 'villager_b': F('f', 'dress', 'pony', dict(skin='skin_1', hair='hair_blond', coat='clay', shirt='cloth_white', legs='cloth_brown', boot='leather', belt='cloth_brown', trim='cloth_white', eye='cloth_blue'), neck='collar'),
 'villager_c': F('thin', 'vest', 'short', dict(skin='skin_4', hair='hair_gray', shirt='ice', coat='cloth_navy', legs='cloth_gray', boot='cloth_black', belt='bark_dark', trim='silver', hat='reed', eye='slate'), hat='cap', neck='collar', beard='short', old=1, glasses='gold'),
 'villager_d': F('stout', 'apron', 'curly', dict(skin='skin_6', hair='hair_gray', shirt='fur_cream', coat='leather', legs='bark_dark', boot='bark_dark', belt='wood_dark', trim='brass', eye='cloth_brown'), beard='full', old=1),
 'villager_e': F('f', 'coat', 'long', dict(skin='skin_2', hair='hair_brown', shirt='cloth_white', coat='cloth_blue', legs='cloth_black', boot='leather', belt='cloth_brown', trim='gold', scarf='cloth_yellow', eye='cloth_green'), neck='scarf'),
 'villager_f': F('f', 'tunic', 'bun', dict(skin='skin_5', hair='hair_black', coat='cloth_pink', shirt='cloth_white', legs='cloth_purple', boot='leather', belt='wood_dark', trim='gold', eye='cloth_brown'), neck='collar'),
 'villager_g': F('a', 'vest', 'messy', dict(skin='skin_1', hair='hair_ginger', shirt='fur_cream', coat='cloth_green', legs='cloth_brown', boot='leather', belt='wood_dark', trim='brass', scarf='cloth_orange', eye='cloth_green'), neck='scarf', freckles=True, patch=True),
 'villager_h': F('stout', 'robe', 'bald', dict(skin='skin_3', hair='salt', coat='cloth_brown', trim='gold', boot='leather', legs='cloth_brown', eye='slate'), beard='full', old=1),
 'villager_i': F('f', 'dress', 'braid', dict(skin='skin_6', hair='hair_black', coat='cloth_teal', shirt='cloth_white', boot='bark_dark', trim='gold', legs='cloth_brown', belt='wood_dark', eye='cloth_brown')),
 'villager_j': F('tall', 'coat', 'swept', dict(skin='skin_2', hair='fur_cream', shirt='cloth_white', coat='berry', legs='cloth_black', boot='cloth_black', belt='cloth_black', trim='silver', eye='cloth_blue'), neck='collar', eyes='narrow'),
 'villager_k': F('stout_f', 'apron', 'bob', dict(skin='skin_4', hair='hair_brown', shirt='ice', coat='cloth_white', legs='cloth_navy', boot='leather', belt='cloth_brown', trim='brass', eye='gold', hat='cloth_red'), hat='headscarf'),
 'villager_l': F('f', 'tunic', 'twin', dict(skin='skin_1', hair='cloth_pink', coat='cloth_purple', shirt='cloth_white', legs='cloth_black', boot='leather', belt='cloth_brown', trim='gold', scarf='cloth_yellow', eye='cloth_purple'), neck='scarf'),
 'merchant': F('stout', 'robe', 'long', dict(skin='skin_3', hair='salt', coat='berry', trim='gold', boot='cloth_purple', legs='cloth_purple', hat='cloth_purple', eye='slate'), hat='wizard', beard='full', old=1),
 'trader': F('a', 'coat', 'short', dict(skin='skin_4', hair='hair_black', shirt='fur_cream', coat='leather', legs='bark_dark', boot='bark_dark', belt='wood_dark', trim='brass', scarf='cloth_red', hat='rust', eye='cloth_brown'), neck='scarf', hat='cap', deck=True),
}
SWAPPABLE = ['coat', 'legs', 'scarf', 'hat', 'shirt']        # what a crowd may vary (by whole ramps, kind for kind)
CLOTH_FAMILIES = {                                          # ramps a swapped part may become, by how light it is: bright cloth, dark cloth, pale cloth
    'bright': ['cloth_red', 'cloth_orange', 'cloth_yellow', 'cloth_green', 'cloth_teal', 'cloth_blue', 'cloth_purple', 'cloth_pink', 'berry', 'reed', 'clay', 'leather'],
    'dark': ['cloth_navy', 'cloth_brown', 'cloth_black', 'cloth_gray', 'bark_dark', 'wood_dark', 'cloth_purple', 'leather'],
    'pale': ['cloth_white', 'fur_cream', 'ice', 'salt', 'cloth_gray'],
}


def family(ramp):
    for k in ('pale', 'dark', 'bright'):
        if ramp in CLOTH_FAMILIES[k]: return k
    return None


def crowd():
    """Forty-eight more, so a crowd is a crowd: builds, ages, skins and hair of every kind, and clothes that go together."""
    r = random.Random(4242)
    skins = ['skin_1', 'skin_2', 'skin_3', 'skin_4', 'skin_5', 'skin_6', 'skin_hobgoblin']
    hairs_n = ['hair_auburn', 'hair_blond', 'fur_cream', 'hair_brown', 'wood_dark', 'hair_black', 'hair_ginger', 'hair_brown', 'hair_black']
    bright = CLOTH_FAMILIES['bright']; dark = CLOTH_FAMILIES['dark']; pale = CLOTH_FAMILIES['pale']
    for i in range(48):
        fem = i % 2 == 0; old = r.random() < 0.22
        build = r.choice(['f', 'f', 'stout_f', 'f'] if fem else ['a', 'stout', 'thin', 'tall', 'a'])
        of = r.choice(['dress', 'dress', 'tunic', 'coat', 'apron', 'vest'] if fem else ['tunic', 'vest', 'coat', 'apron', 'vest', 'robe'])
        hair = r.choice(['pony', 'long', 'bob', 'bun', 'braid', 'curly', 'twin', 'long', 'swept'] if fem else ['short', 'messy', 'crest', 'swept', 'curly', 'short', 'bald', 'pony'])
        if old and hair in ('twin', 'crest'): hair = 'bun' if fem else 'short'
        cols = dict(skin=r.choice(skins), hair='hair_gray' if old and r.random() < 0.7 else ('salt' if old else r.choice(hairs_n)), coat=r.choice(bright), shirt=r.choice(pale),
                    legs=r.choice(dark), boot=r.choice(['leather', 'bark_dark', 'wood_dark', 'cloth_black']), belt=r.choice(['wood_dark', 'cloth_brown', 'bark_dark']), trim=r.choice(['brass', 'gold', 'silver']),
                    scarf=r.choice(bright), eye=r.choice(['cloth_blue', 'cloth_green', 'cloth_brown', 'hair_black', 'slate']))
        if cols['scarf'] == cols['coat']: cols['scarf'] = r.choice(pale)
        o = F(build, of, hair, cols, neck=r.choice([None, 'collar', 'scarf']), old=1 if old else 0)
        if not fem and hair != 'bald' and r.random() < (0.55 if old else 0.3): o['beard'] = r.choice(['short', 'full'])
        if not fem and hair == 'bald': o['beard'] = r.choice(['full', 'short', 'none'])
        if r.random() < 0.36 and hair not in ('bun', 'twin'):
            o['hat'] = r.choice((['straw', 'cap', 'bandana', 'hood', 'beanie', 'beret', 'headscarf'] if fem else ['straw', 'cap', 'bandana', 'hood', 'beanie', 'beret']) if of != 'robe' else ['hood']); cols['hat'] = 'straw' if o['hat'] == 'straw' else r.choice(bright + dark)
        if r.random() < (0.35 if old else 0.12): o['glasses'] = r.choice(['gold', 'iron', 'wood_dark'])
        if not old and r.random() < 0.22: o['freckles'] = True
        if r.random() < 0.18: o['patch'] = True
        o['eyes'] = 'sleepy' if old and r.random() < 0.5 else r.choice(['round', 'round', 'round', 'narrow'])
        if not fem and o.get('beard', 'none') == 'none' and r.random() < 0.15: o['beard'] = 'moustache'
        if cols['skin'] in ('skin_5', 'skin_6') and cols['hair'] in ('hair_black', 'wood_dark') and r.random() < 0.5: cols['hair'] = r.choice(['hair_brown', 'hair_auburn', 'hair_gray'])
        if not night_apart(cols['skin'], cols['hair']):                  # keep a face apart from its hair at night (its own die, so the rest of the crowd stays)
            d = random.Random(900 + i)
            pick = (['hair_gray', 'salt'] if old else []) + (['hair_black'] if d.random() < 0.6 else []) + d.sample(['hair_black', 'hair_brown', 'hair_auburn', 'hair_ginger', 'hair_blond', 'wood_dark', 'fur_cream'], 7)
            cols['hair'] = next(h for h in pick if night_apart(cols['skin'], h))
        if not fem and hair == 'pony': o['hair'] = {33: 'short', 39: 'messy'}.get(i, 'lowpony')      # 1.25.0: a tail high on the side is a girl's, and the player took two bearded men for women
        PEOPLE['villager_m%02d' % (i + 1)] = o
    for n in ('villager_m16', 'villager_m38'): PEOPLE[n]['beard'] = 'stubble'      # 1.27.0: two young men with a tail at the nape, and a woman with her hair cut short: nobody should have to look twice
    PEOPLE['villager_m39']['earrings'] = 'hoop'


KIDS = {
 'child_a': F('child', 'tunic', 'messy', dict(skin='skin_2', hair='hair_brown', coat='cloth_green', legs='cloth_brown', boot='leather', belt='wood_dark', trim='brass', eye='cloth_brown')),
 'child_b': F('child', 'dress', 'twin', dict(skin='skin_1', hair='hair_blond', coat='cloth_pink', shirt='cloth_white', legs='cloth_brown', boot='leather', belt='cloth_brown', trim='cloth_white', eye='cloth_blue')),
 'child_c': F('child', 'vest', 'short', dict(skin='skin_5', hair='hair_black', shirt='fur_cream', coat='cloth_blue', legs='cloth_navy', boot='bark_dark', belt='wood_dark', trim='brass', eye='cloth_brown'), neck='scarf'),
 'child_d': F('child', 'tunic', 'pony', dict(skin='skin_3', hair='hair_ginger', coat='cloth_yellow', legs='cloth_navy', boot='leather', belt='cloth_brown', trim='brass', eye='cloth_green')),
 'child_e': F('child', 'dress', 'bob', dict(skin='skin_6', hair='hair_black', coat='cloth_purple', shirt='cloth_white', legs='cloth_black', boot='leather', belt='cloth_brown', trim='gold', eye='cloth_brown')),
 'child_f': F('child', 'tunic', 'flattop', dict(skin='skin_4', hair='wood_dark', coat='cloth_red', legs='cloth_brown', boot='bark_dark', belt='wood_dark', trim='brass', eye='cloth_brown')),
 'child_g': F('child', 'vest', 'swept', dict(skin='skin_2', hair='fur_cream', shirt='cloth_white', coat='cloth_teal', legs='cloth_gray', boot='leather', belt='cloth_brown', trim='silver', eye='cloth_blue'), hat='cap', cols_hat='cloth_orange'),
 'child_h': F('child', 'dress', 'braid', dict(skin='skin_hobgoblin', hair='hair_auburn', coat='reed', shirt='fur_cream', legs='cloth_brown', boot='leather', belt='wood_dark', trim='gold', eye='cloth_green')),
}
KIDS['child_g']['cols']['hat'] = 'cloth_orange'

# 1.21.0: the shop's collectors and patrons. There was one of each (the trader, the merchant), so every collector who came in was the same man.
# A collector wears a long coat and a box of cards at the belt; a patron is dressed in rich colors with gold on them.
FINE = {
 'collector_a': F('f', 'coat', 'bob', dict(skin='skin_2', hair='hair_auburn', shirt='fur_cream', coat='cloth_teal', legs='cloth_black', boot='leather', belt='wood_dark', trim='brass', scarf='cloth_yellow', hat='berry', eye='cloth_green'), neck='scarf', hat='beret', glasses='gold', deck=True),
 'collector_b': F('thin', 'coat', 'short', dict(skin='skin_3', hair='hair_gray', shirt='cloth_white', coat='cloth_navy', legs='cloth_gray', boot='cloth_black', belt='bark_dark', trim='silver', scarf='cloth_red', hat='cloth_brown', eye='slate'), neck='collar', hat='cap', glasses='iron', beard='short', old=1, deck=True),
 'collector_c': F('stout_f', 'coat', 'curly', dict(skin='skin_6', hair='hair_brown', shirt='cloth_white', coat='cloth_purple', legs='cloth_black', boot='bark_dark', belt='wood_dark', trim='gold', scarf='cloth_orange', eye='cloth_brown'), neck='scarf', deck=True),
 'collector_d': F('tall', 'coat', 'swept', dict(skin='skin_1', hair='hair_blond', shirt='ice', coat='cloth_green', legs='bark_dark', boot='leather', belt='cloth_brown', trim='brass', scarf='cloth_blue', eye='cloth_blue'), neck='scarf', freckles=True, deck=True),
 'collector_e': F('f', 'coat', 'long', dict(skin='skin_1', hair='hair_ginger', shirt='cloth_white', coat='clay', legs='cloth_navy', boot='wood_dark', belt='cloth_brown', trim='brass', hat='cloth_teal', eye='cloth_green'), neck='collar', hat='beanie', deck=True),
 'collector_f': F('stout', 'coat', 'bald', dict(skin='skin_5', hair='hair_black', shirt='fur_cream', coat='cloth_red', legs='cloth_black', boot='bark_dark', belt='wood_dark', trim='gold', eye='cloth_brown'), neck='collar', beard='full', glasses='gold', deck=True),
 'collector_g': F('a', 'coat', 'crest', dict(skin='skin_hobgoblin', hair='hair_black', shirt='fur_cream', coat='cloth_blue', legs='cloth_brown', boot='leather', belt='bark_dark', trim='brass', scarf='cloth_yellow', eye='gold'), neck='scarf', deck=True),
 'patron_a': F('f', 'dress', 'bun', dict(skin='skin_2', hair='salt', coat='berry', shirt='cloth_white', legs='cloth_purple', boot='cloth_purple', belt='gold', trim='gold', eye='slate'), neck='collar', old=1, glasses='gold'),
 'patron_b': F('tall', 'coat', 'swept', dict(skin='skin_3', hair='hair_gray', shirt='cloth_white', coat='cloth_navy', legs='cloth_black', boot='cloth_black', belt='gold', trim='gold', scarf='berry', eye='cloth_blue'), neck='scarf', beard='moustache', old=1),
 'patron_c': F('stout_f', 'dress', 'long', dict(skin='skin_5', hair='hair_black', coat='cloth_purple', shirt='fur_cream', legs='cloth_purple', boot='bark_dark', belt='gold', trim='gold', hat='cloth_yellow', eye='cloth_brown'), neck='collar', hat='beret'),
 'patron_d': F('stout', 'robe', 'short', dict(skin='skin_4', hair='wood_dark', coat='cloth_teal', trim='gold', boot='bark_dark', legs='cloth_brown', hat='berry', eye='cloth_brown'), hat='cap', beard='full'),
 'patron_e': F('f', 'dress', 'braid', dict(skin='skin_1', hair='hair_blond', coat='cloth_blue', shirt='cloth_white', legs='cloth_navy', boot='cloth_black', belt='gold', trim='gold', eye='cloth_blue'), neck='collar'),
 'patron_f': F('a', 'robe', 'bald', dict(skin='skin_6', hair='salt', coat='cloth_red', trim='gold', boot='cloth_black', legs='cloth_brown', eye='cloth_brown'), beard='short', old=1),
 'patron_g': F('f', 'coat', 'pony', dict(skin='skin_4', hair='hair_auburn', shirt='cloth_white', coat='fur_cream', legs='cloth_brown', boot='leather', belt='gold', trim='gold', scarf='berry', eye='cloth_green'), neck='scarf'),
 # 1.24.0: the eleven at the back table of the Gilded Hand, who play for the travel tools (src/tool_duel.gd). Each is dressed for where they come from.
 'rival_forest': F('f', 'apron', 'braid', dict(skin='skin_1', hair='hair_ginger', shirt='cloth_white', coat='reed', legs='cloth_brown', boot='leather', belt='wood_dark', trim='cloth_white', hat='cloth_green', eye='cloth_green'), hat='headscarf', neck='collar', freckles=True),
 'rival_autumn': F('stout', 'jerkin', 'short', dict(skin='skin_2', hair='hair_brown', shirt='fur_cream', coat='cloth_yellow', legs='cloth_brown', boot='leather', belt='wood_dark', trim='brass', hat='straw', eye='cloth_brown'), hat='veil', beard='moustache'),
 'rival_coast': F('f', 'coat', 'braid', dict(skin='skin_4', hair='hair_gray', shirt='cloth_white', coat='cloth_navy', legs='cloth_gray', boot='cloth_black', belt='cloth_black', trim='gold', hat='cloth_white', eye='slate'), hat='captain', neck='collar', old=1),
 'rival_swamp': F('thin', 'coat', 'long', dict(skin='skin_3', hair='salt', shirt='cloth_gray', coat='cloth_yellow', legs='reed', boot='bark_dark', belt='wood_dark', trim='brass', hat='cloth_yellow', eye='cloth_green'), hat='souwester', beard='full', old=1),
 'rival_fungal': F('f', 'coat', 'buns', dict(skin='skin_6', hair='hair_black', shirt='cloth_white', coat='cloth_purple', legs='cloth_black', boot='bark_dark', belt='wood_dark', trim='silver', eye='cloth_brown'), neck='collar', glasses='gold', mask=True),
 'rival_steppe': F('a', 'vest', 'short', dict(skin='skin_3', hair='hair_auburn', shirt='cloth_red', coat='leather', legs='cloth_navy', boot='bark_dark', belt='wood_dark', trim='brass', hat='cloth_orange', eye='cloth_blue'), hat='beanie', beard='short', rope=True),
 'rival_desert': F('f', 'robe', 'long', dict(skin='skin_5', hair='hair_black', coat='cloth_orange', shirt='fur_cream', trim='gold', boot='leather', legs='cloth_brown', hat='fur_cream', eye='gold'), hat='wrap', goggles='copper'),
 'rival_barrens': F('tall', 'coat', 'swept', dict(skin='skin_1', hair='hair_gray', shirt='cloth_gray', coat='cloth_black', legs='cloth_black', boot='cloth_black', belt='wood_dark', trim='cloth_purple', scarf='cloth_purple', hat='cloth_black', eye='slate'), hat='tophat', neck='scarf', eyes='narrow', beard='chops'),
 'rival_volcanic': F('stout_f', 'apron', 'short', dict(skin='skin_2', hair='hair_blond', shirt='cloth_gray', coat='leather', legs='cloth_black', boot='bark_dark', belt='wood_dark', trim='brass', eye='cloth_blue'), goggles='crystal_blue', patch=True),
 'rival_crystal': F('thin', 'coat', 'afro', dict(skin='skin_1', hair='salt', shirt='cloth_white', coat='cloth_teal', legs='cloth_gray', boot='cloth_black', belt='cloth_black', trim='gold', scarf='cloth_red', eye='cloth_purple'), neck='collar', glasses='iron', beard='moustache', old=1),
 'rival_tundra': F('f', 'coat', 'braid', dict(skin='skin_1', hair='hair_blond', shirt='ice', coat='cloth_brown', legs='cloth_navy', boot='cloth_black', belt='wood_dark', trim='fur_cream', eye='cloth_blue'), neck='fur', eyes='narrow'),
 # 1.25.0: everybody with a name has a look of their own (the smith and the tavern keeper were one man in other clothes). How they are up close: art360_faces.py FACE.
 'keeper_market': F('f', 'coat', 'wavy', dict(skin='skin_3', hair='hair_black', shirt='fur_cream', coat='berry', legs='cloth_purple', boot='leather', belt='wood_dark', trim='gold', scarf='cloth_purple', eye='cloth_green'), neck='scarf', eyes='narrow', named={'streak': 1, 'shawl': 'cloth_purple', 'fringe': 'gold'}),
 'keeper_bakery': F('stout_f', 'apron', 'bun', dict(skin='skin_1', hair='hair_blond', shirt='clay', coat='cloth_white', legs='cloth_brown', boot='leather', belt='cloth_brown', trim='brass', scarf='cloth_red', hat='cloth_white', eye='cloth_blue'), neck='collar', hat='toque'),
 'keeper_apoth': F('f', 'robe', 'lowpony', dict(skin='skin_2', hair='fur_cream', coat='cloth_green', trim='reed', boot='leather', legs='cloth_brown', scarf='cloth_teal', eye='cloth_green'), eyes='sleepy', named={'sash': 'leather'}),
 'keeper_smith': F('stout', 'apron', 'bald', dict(skin='skin_6', hair='hair_gray', shirt='cloth_red', coat='leather', legs='bark_dark', boot='bark_dark', belt='wood_dark', trim='iron', eye='cloth_brown'), beard='full', old=1),
 'keeper_outfit': F('f', 'dress', 'bun', dict(skin='skin_5', hair='hair_black', coat='cloth_pink', shirt='cloth_white', legs='cloth_purple', boot='leather', belt='gold', trim='gold', scarf='cloth_yellow', eye='cloth_brown'), neck='collar', glasses='gold', named={'pins': 'silver'}),
 'keeper_exchange': F('tall', 'coat', 'slick', dict(skin='skin_4', hair='hair_black', shirt='cloth_white', coat='cloth_navy', legs='cloth_black', boot='cloth_black', belt='cloth_black', trim='gold', scarf='cloth_teal', eye='gold'), neck='scarf', beard='goatee', eyes='narrow', eyewear='monocle'),
 'keeper_tavern': F('stout', 'vest', 'receding', dict(skin='skin_3', hair='salt', shirt='cloth_white', coat='cloth_green', legs='cloth_brown', boot='leather', belt='wood_dark', trim='brass', eye='cloth_blue'), beard='walrus', old=1),
 'keeper_guild': F('f', 'coat', 'undercut', dict(skin='skin_4', hair='hair_auburn', shirt='cloth_gray', coat='cloth_blue', legs='cloth_navy', boot='bark_dark', belt='leather', trim='gold', scarf='cloth_red', eye='cloth_brown'), neck='scarf', named={'plate': 1}),
 'keeper_rival': F('tall', 'coat', 'long', dict(skin='skin_1', hair='hair_black', shirt='cloth_gray', coat='cloth_purple', legs='cloth_black', boot='cloth_black', belt='cloth_black', trim='silver', scarf='cloth_gray', eye='cloth_purple'), neck='collar', beard='goatee', eyes='narrow', named={'streak': 1}),
 'keeper_stable': F('a', 'vest', 'messy', dict(skin='skin_1', hair='hair_ginger', shirt='fur_cream', coat='cloth_green', legs='cloth_brown', boot='leather', belt='wood_dark', trim='brass', scarf='cloth_orange', eye='cloth_green'), neck='scarf', freckles=True, named={'sash': 'leather'}),
 'keeper_arena': F('tall', 'coat', 'sidepart', dict(skin='skin_2', hair='hair_gray', shirt='cloth_white', coat='cloth_red', legs='cloth_black', boot='cloth_black', belt='gold', trim='gold', scarf='cloth_white', eye='cloth_blue'), neck='collar', beard='short', old=1, named={'epaulettes': 1, 'medal': 1}),
 'keeper_hall': F('thin', 'coat', 'receding', dict(skin='skin_5', hair='salt', shirt='cloth_white', coat='cloth_teal', legs='cloth_gray', boot='cloth_black', belt='cloth_black', trim='gold', scarf='cloth_yellow', eye='cloth_brown'), neck='collar', glasses='iron', beard='moustache', old=1),
 'player_jory': F('thin', 'apron', 'messy', dict(skin='skin_2', hair='hair_brown', shirt='cloth_yellow', coat='cloth_white', legs='cloth_brown', boot='leather', belt='wood_dark', trim='brass', eye='cloth_brown'), freckles=True),
 'player_petra': F('f', 'vest', 'bob', dict(skin='skin_3', hair='hair_black', shirt='reed', coat='bark_dark', legs='cloth_brown', boot='bark_dark', belt='wood_dark', trim='brass', hat='cloth_green', eye='cloth_green'), hat='hood', eyes='narrow', freckles=True),
 'player_wyn': F('stout', 'apron', 'short', dict(skin='skin_2', hair='hair_auburn', shirt='cloth_blue', coat='cloth_brown', legs='cloth_brown', boot='leather', belt='wood_dark', trim='brass', scarf='cloth_red', hat='straw', eye='cloth_blue'), hat='straw'),
 'player_tamsin': F('f', 'dress', 'pigtails', dict(skin='skin_1', hair='hair_ginger', coat='cloth_yellow', shirt='cloth_white', legs='cloth_green', boot='leather', belt='cloth_green', trim='cloth_green', eye='cloth_green'), freckles=True, named={'flower': 1}),
 'player_garrick': F('stout', 'tunic', 'buzz', dict(skin='skin_4', hair='hair_black', coat='cloth_white', legs='cloth_navy', boot='cloth_black', belt='wood_dark', trim='cloth_navy', hat='cloth_navy', eye='slate'), hat='beanie', beard='stubble', named={'stripes': 'cloth_navy'}),
 'player_brenna': F('stout_f', 'robe', 'bob', dict(skin='skin_2', hair='hair_brown', coat='cloth_brown', trim='reed', boot='bark_dark', legs='cloth_brown', hat='reed', eye='cloth_green'), hat='headscarf', eyes='sleepy'),
 'player_fenn': F('thin', 'coat', 'shaggy', dict(skin='skin_1', hair='fur_cream', shirt='cloth_gray', coat='cloth_teal', legs='cloth_brown', boot='bark_dark', belt='wood_dark', trim='brass', scarf='cloth_orange', hat='berry', eye='cloth_teal'), hat='mushroom', neck='scarf', eyes='sleepy', beard='goatee'),
 'player_hale': F('a', 'vest', 'lowpony', dict(skin='skin_hobgoblin', hair='hair_brown', shirt='cloth_white', coat='leather', legs='cloth_navy', boot='bark_dark', belt='wood_dark', trim='brass', scarf='cloth_red', hat='leather', eye='cloth_brown'), hat='drover', neck='scarf', beard='moustache', eyes='narrow', named={'feather': 'fur_fox'}),
 'player_isolde': F('f', 'robe', 'bald', dict(skin='skin_1', hair='hair_gray', coat='ice', trim='cloth_white', boot='cloth_gray', legs='cloth_gray', hat='ice', eye='cloth_blue'), hat='habit', eyes='narrow'),
 'player_dunstan': F('tall', 'robe', 'short', dict(skin='skin_4', hair='hair_black', coat='cloth_orange', trim='gold', boot='leather', legs='cloth_brown', hat='sand', eye='cloth_brown'), hat='wrap', beard='short', eyes='narrow'),
 'player_rurik': F('stout', 'jerkin', 'topknot', dict(skin='skin_2', hair='hair_ginger', shirt='cloth_gray', coat='cloth_black', legs='bark_dark', boot='bark_dark', belt='iron', trim='fur_cream', eye='gold'), beard='full', neck='fur'),
 'player_maeve': F('f', 'robe', 'long', dict(skin='skin_5', hair='hair_gray', coat='cloth_purple', trim='bark_dark', boot='bark_dark', legs='cloth_black', scarf='cloth_black', eye='slate'), eyes='narrow', old=1, named={'shawl': 'cloth_black', 'pins': 'fur_cream'}),
 'player_corwin': F('tall', 'coat', 'slick', dict(skin='skin_1', hair='hair_gray', shirt='cloth_purple', coat='cloth_black', legs='cloth_black', boot='cloth_black', belt='cloth_black', trim='silver', scarf='cloth_purple', eye='cloth_purple'), neck='scarf', glasses='iron'),
 'player_gilded': F('a', 'coat', 'long', dict(skin='skin_3', hair='hair_black', shirt='cloth_black', coat='cloth_red', legs='cloth_black', boot='cloth_black', belt='gold', trim='gold', scarf='cloth_black', hat='cloth_black', eye='gold'), hat='drover', neck='scarf', beard='goatee', named={'halfmask': 'gold', 'feather': 'petal_red'}),
 'master_ashgrove': F('f', 'dress', 'bun', dict(skin='skin_1', hair='salt', coat='cloth_green', shirt='cloth_white', legs='cloth_green', boot='cloth_black', belt='gold', trim='gold', scarf='reed', hat='gold', eye='cloth_green'), neck='fur', hat='circlet'),
 'master_corvane': F('a', 'robe', 'locs', dict(skin='skin_5', hair='hair_black', coat='cloth_yellow', trim='cloth_orange', boot='leather', legs='cloth_brown', scarf='cloth_orange', eye='gold'), beard='goatee'),
 'master_maelis': F('f', 'coat', 'afro', dict(skin='skin_6', hair='hair_black', shirt='cloth_purple', coat='cloth_white', legs='cloth_purple', boot='cloth_black', belt='gold', trim='gold', scarf='cloth_purple', hat='gold', eye='cloth_brown'), hat='circlet', neck='collar', named={'epaulettes': 1, 'medal': 1}),
 'wren': F('f', 'apron', 'bun', dict(skin='skin_3', hair='hair_gray', shirt='ice', coat='cloth_navy', legs='cloth_brown', boot='leather', belt='wood_dark', trim='brass', scarf='cloth_red', eye='cloth_brown'), neck='collar', old=1, glasses='gold', named={'pins': 'petal_yellow'}),      # who ran the press for your grandmother: she was the trader in other colors
}
WOMEN = ('f', 'stout_f')
def is_woman(name, o): return o['build'] in WOMEN or (o['build'] == 'child' and (o['outfit'] == 'dress' or o['hair'] in ('twin', 'braid', 'pony')))
