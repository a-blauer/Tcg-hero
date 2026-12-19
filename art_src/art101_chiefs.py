"""1.0: THE VILLAGE CHIEFS (96 px frames, one sheet each, assets/creatures/chiefs/<village>.png).

Every village's chief used to be its zone's second-rank foe drawn bigger. Now each of the 36 has a drawing of its own, built from one
rig (a goblin-kin body: race, build, clothes, headgear, weapon, a few extras) so that a chief reads at a glance as the boss of the
place: bigger than its folk, its own silhouette, its own weapon.

Frames (the game's, as for every humanoid foe): 0-1 standing; 2-5 walking; 6 winding up; 9 wound right up; 7 the blow (or the shot);
10 following through; 8 hurt; 11-12 coming toward you; 13-14 going away. One row: a chief is always drawn in its own colours."""
import math, os, sys
import numpy as np
from PIL import Image
from art101_kit import Canvas, R, shift, check, PROJ
from art101_rig import rot, add, lerp, blade, eye, top_light

S = 96; G = 93.0

SKIN = {'goblin': ['ink:0', 'skin_goblin:0', 'skin_goblin:1', 'skin_goblin:2', 'skin_goblin:3', 'skin_goblin:4'],
        'hob': ['ink:0', 'skin_hobgoblin:0', 'skin_hobgoblin:1', 'skin_hobgoblin:2', 'skin_hobgoblin:3', 'skin_hobgoblin:4'],
        'troll': ['ink:0', 'slate:1', 'slate:2', 'slate:3', 'slate:4', 'slate:5'],
        'lizard': ['ink:0', 'grass_swamp:1', 'grass_swamp:2', 'grass_swamp:3', 'grass_swamp:4', 'grass_swamp:5'],
        'ghoul': ['ink:0', 'ground_crystal:1', 'ground_crystal:2', 'ground_crystal:4', 'ground_crystal:5', 'ground_crystal:6'],
        'bone': ['ink:1', 'bark_pale:0', 'bark_pale:1', 'salt:1', 'salt:2', 'salt:4'],
        'straw': ['ink:0', 'straw:0', 'straw:1', 'straw:2', 'straw:3', 'straw:4']}
METAL = R(['ink:0', 'iron:0', 'iron:1', 'iron:2', 'steel:2', 'steel:4'])
WOOD = R(['ink:0', 'wood_dark:1', 'wood:1', 'wood:2', 'wood:3'])
BONE = R(['ink:1', 'bark_pale:0', 'bark_pale:1', 'salt:1', 'salt:2', 'salt:4'])
GOLD = R(['ink:1', 'gold:0', 'gold:1', 'gold:2', 'gold:3', 'gold:4'])
TOOTH = R(['coal:2', 'salt:0', 'salt:1', 'salt:2', 'salt:4'])
CROW = R(['ink:0', 'cloth_black:1', 'cloth_black:2', 'cloth_black:3'])


def c(name, k=0):
    """A cloth ramp by palette name."""
    return R(['ink:0'] + ['%s:%d' % (name, i) for i in range(5)])


def G_(name):
    return R(['ink:0'] + ['%s:%d' % (name, i) for i in range(5)])


# ---- the 36 chiefs. race, build (k: size, fat), coat (ramp, long), hat, weapon, glow (eyes and magic), extras
CH = {
    'meadow_hedgerow':   dict(race='goblin', coat='cloth_green', hat='hood', hatc='cloth_green', wpn='bow', glow='magic_gold', x=['rope', 'quiver']),
    'meadow_lookout':    dict(race='goblin', coat='leather', hat='feather', hatc='cloth_red', wpn='bow', glow='magic_gold', x=['pauldrons', 'necklace'], k=1.06),
    'meadow_orchard':    dict(race='goblin', coat='cloth_brown', hat='wide', hatc='straw', wpn='sling', glow='magic_gold', x=['beard', 'apron'], fat=True),
    'forest_logging':    dict(race='goblin', coat='cloth_red', hat='helm', hatc='iron', wpn='axe', glow='magic_gold', x=['tusks', 'belt'], k=1.05),
    'forest_thornkeep':  dict(race='goblin', coat='cloth_green', hat='horned', hatc='bark', wpn='spear', glow='magic_red', x=['pauldrons', 'thorns', 'cape'], k=1.12),
    'forest_webwood':    dict(race='goblin', coat='cloth_purple', hat='hood', hatc='cloth_black', wpn='spear', glow='magic_violet', x=['spider', 'long']),
    'desert_boneyard':   dict(race='goblin', coat='cloth_brown', hat='skull', hatc='bone', wpn='staff', orb='magic_violet', glow='magic_violet', x=['necklace']),
    'desert_dig':        dict(race='goblin', coat='leather', hat='miner', hatc='brass', wpn='pick', glow='magic_gold', x=['belt', 'tusks']),
    'desert_market':     dict(race='goblin', coat='cloth_purple', hat='turban', hatc='cloth_yellow', wpn='staff', orb='magic_gold', glow='magic_gold', x=['gold', 'long'], fat=True),
    'tundra_barrows':    dict(race='troll', coat='cloth_navy', hat='mask', hatc='bone', wpn='staff', orb='magic_blue', glow='magic_blue', x=['long', 'necklace'], k=1.2),
    'tundra_camp':       dict(race='troll', coat='fur_cream', hat='fur_horned', hatc='fur_cream', wpn='hammer', glow='magic_blue', x=['tusks', 'pauldrons', 'hair'], k=1.3),
    'tundra_seals':      dict(race='troll', coat='leather', hat='fur', hatc='fur_cream', wpn='club', glow='magic_blue', x=['tusks', 'hair'], k=1.28, fat=True),
    'swamp_coven':       dict(race='goblin', coat='cloth_green', hat='witch', hatc='cloth_black', wpn='staff', orb='magic_green', glow='magic_green', x=['long', 'hunch', 'necklace']),
    'swamp_pumps':       dict(race='goblin', coat='cloth_teal', hat='bandana', hatc='cloth_yellow', wpn='ladle', glow='magic_green', x=['goggles', 'apron']),
    'swamp_stilts':      dict(race='lizard', coat='leather', hat='fin', hatc='cloth_teal', wpn='spear', glow='magic_gold', x=['tail']),
    'volcanic_cult':     dict(race='hob', coat='cloth_red', hat='hood_tall', hatc='cloth_red', wpn='staff', orb='fire', glow='fire', x=['long', 'necklace'], k=1.1),
    'volcanic_forge':    dict(race='hob', coat='leather', hat='none', hatc='leather', wpn='hammer', glow='fire', x=['apron', 'beard', 'tusks'], k=1.18),
    'volcanic_roost':    dict(race='hob', coat='cloth_black', hat='feather', hatc='cloth_red', wpn='cleaver', glow='fire', x=['cape', 'pauldrons'], k=1.12),
    'crystal_claims':    dict(race='goblin', coat='cloth_blue', hat='miner', hatc='iron', wpn='pick', glow='magic_teal', x=['belt', 'crystal']),
    'crystal_mine':      dict(race='goblin', coat='leather', hat='helm', hatc='iron', wpn='crystal_hammer', glow='magic_teal', x=['goggles', 'pauldrons'], k=1.06),
    'crystal_warrens':   dict(race='ghoul', coat='cloth_purple', hat='hood', hatc='cloth_black', wpn='cleaver', glow='magic_pink', x=['long', 'hunch']),
    'coast_beacon':      dict(race='goblin', coat='cloth_blue', hat='bandana', hatc='cloth_red', wpn='harpoon', glow='magic_gold', x=['lantern', 'eyepatch']),
    'coast_fort':        dict(race='goblin', coat='cloth_navy', hat='tricorn', hatc='cloth_black', wpn='sword', glow='magic_gold', x=['eyepatch', 'gold', 'long'], fat=True, k=1.06),
    'coast_reach':       dict(race='goblin', coat='cloth_red', hat='tricorn', hatc='leather', wpn='harpoon', glow='magic_gold', x=['beard', 'belt']),
    'autumn_crowfields': dict(race='straw', coat='cloth_brown', hat='wide', hatc='cloth_black', wpn='staff', orb='fire', glow='fire', x=['crow', 'long']),
    'autumn_hamlet':     dict(race='straw', coat='cloth_red', hat='horned', hatc='iron', wpn='scythe', glow='fire', x=['cape']),
    'autumn_mill':       dict(race='goblin', coat='cloth_white', hat='cap', hatc='cloth_white', wpn='club', glow='magic_gold', x=['apron', 'beard'], fat=True),
    'fungal_farm':       dict(race='goblin', coat='cloth_purple', hat='shroom', hatc='petal_violet', wpn='staff', orb='magic_teal', glow='magic_teal', x=['long', 'necklace']),
    'fungal_glow':       dict(race='goblin', coat='leather', hat='shroom_small', hatc='leaf_autumn', wpn='ladle', glow='magic_teal', x=['apron', 'goggles']),
    'fungal_hollow':     dict(race='hob', coat='cloth_teal', hat='helm', hatc='iron', wpn='club', glow='magic_teal', x=['pauldrons', 'shrooms', 'tusks'], k=1.14),
    'steppe_sentinels':  dict(race='hob', coat='leather', hat='feather', hatc='cloth_blue', wpn='staff', orb='magic_blue', glow='magic_blue', x=['long', 'necklace', 'braids'], k=1.08),
    'steppe_stones':     dict(race='hob', coat='cloth_brown', hat='fur', hatc='fur_fox', wpn='bow', glow='magic_gold', x=['quiver', 'tusks'], k=1.1),
    'steppe_warcamp':    dict(race='hob', coat='cloth_red', hat='horned', hatc='iron', wpn='sword_big', glow='magic_red', x=['cape', 'pauldrons', 'tusks', 'plume'], k=1.28),
    'barrens_dig':       dict(race='goblin', coat='cloth_gray', hat='skull', hatc='bone', wpn='pick', glow='magic_violet', x=['belt']),
    'barrens_ossuary':   dict(race='bone', coat='cloth_black', hat='bone_crown', hatc='bone', wpn='cleaver', glow='magic_violet', x=['cape', 'necklace'], k=1.1),
    'barrens_well':      dict(race='goblin', coat='cloth_gray', hat='hood', hatc='cloth_brown', wpn='shovel', glow='magic_gold', x=['hunch', 'long']),
}
RANGED = {'bow', 'sling', 'staff', 'harpoon'}


def ramp_of(name):
    if name in ('iron',): return METAL
    if name in ('bone',): return BONE
    if name in ('brass', 'gold', 'straw', 'bark', 'leather', 'fur_cream', 'fur_fox', 'petal_violet', 'leaf_autumn', 'fire'):
        base = {'fire': 'fire'}.get(name, name)
        from art101_kit import RAMPS
        n = len(RAMPS[base]); return R(['ink:0'] + ['%s:%d' % (base, i) for i in range(min(5, n))])
    return c(name)


def weapon(C, kind, hand, ang, cfg, glow_r, far=False, lit=0.5):
    """kind at the hand, pointing ang (0 = straight up, + = forward)."""
    d = (math.sin(ang), -math.cos(ang)); nrm = (d[1], -d[0])
    at = lambda t, s=0.0: (hand[0] + d[0] * t + nrm[0] * s, hand[1] + d[1] * t + nrm[1] * s)
    if kind in ('club', 'axe', 'hammer', 'crystal_hammer', 'pick', 'shovel', 'ladle', 'spear', 'staff', 'harpoon', 'scythe', 'cleaver_x'):
        L = {'club': 16, 'axe': 20, 'hammer': 22, 'crystal_hammer': 22, 'pick': 20, 'shovel': 22, 'ladle': 18, 'spear': 26, 'staff': 27, 'harpoon': 26, 'scythe': 27}[kind]
        back = {'spear': 8, 'staff': 10, 'harpoon': 8, 'scythe': 6, 'shovel': 4}.get(kind, 3)
        if kind == 'club':
            m = C.limb([at(-back), at(L * 0.4), at(L)], [1.4, 2.2, 3.6]); C.paint(m, WOOD, steps=[1, 2, 3], mix=0.0)
            for t in (0.6, 0.85): blade(C, METAL, at(L * t, 2), at(L * t + 1, 5), 1.0, glint=False)
        else:
            C.paint(C.cap(at(-back), at(L), 1.0), WOOD, steps=[2, 3, 4], mix=0.0)
        if kind == 'axe':
            C.paint(C.poly([at(L - 7, 0), at(L - 9, 7), at(L - 1, 9), at(L, 0)]), METAL, steps=[2, 3, 4], mix=0.0)
            C.set(C.cap(at(L - 9, 7), at(L - 1, 9), 0.6), 5)
        elif kind in ('hammer', 'crystal_hammer'):
            hm = C.poly([at(L - 6, -5), at(L - 6, 6), at(L + 2, 6), at(L + 2, -5)])
            if kind == 'hammer': C.paint(hm, METAL, steps=[1, 2, 3, 4], mix=0.0)
            else:
                cr = R(['ink:0', 'crystal_blue:0', 'crystal_blue:1', 'crystal_blue:2', 'crystal_blue:3', 'crystal_blue:4'])
                C.paint(hm, cr, steps=[2, 3, 4], mix=0.0); blade(C, cr, at(L - 2, 6), at(L - 2, 11), 2.4)
        elif kind == 'pick':
            pk = C.limb([at(L - 1, -8), at(L + 1, 0), at(L - 1, 8)], [0.8, 2.0, 0.8]); C.paint(pk, METAL, steps=[2, 3, 4], mix=0.0)
        elif kind == 'shovel':
            C.paint(C.poly([at(L - 2, -4), at(L - 2, 4), at(L + 6, 3), at(L + 8, 0), at(L + 6, -3)]), METAL, steps=[2, 3, 4], mix=0.0)
        elif kind == 'ladle':
            C.paint(C.ell(*at(L + 2), 4.0, 3.2, -ang), METAL, steps=[1, 2, 3, 4], mix=0.0); C.flat(C.ell(*at(L + 2, 0.5), 2.2, 1.4, -ang), glow_r, 2, glow=True)
        elif kind == 'spear':
            blade(C, METAL, at(L - 1), at(L + 7), 2.0)
        elif kind == 'harpoon':
            blade(C, METAL, at(L - 1), at(L + 7), 2.0)
            for s_ in (1, -1): blade(C, METAL, at(L + 1, 0), at(L - 2, 3 * s_), 0.9, glint=False)
            C.paint(C.limb([at(2), at(-3, -4), at(-8, -2)], [0.6, 0.6, 0.6]), R(['ink:0', 'straw:1', 'straw:2']), steps=[1, 2], mix=0.0)
        elif kind == 'staff':
            O = R(['ink:0'] + ['%s:%d' % (cfg.get('orb', 'magic_violet'), i) for i in range(5)]) if cfg.get('orb') != 'fire' else R(['ember:0', 'fire:1', 'fire:2', 'fire:3', 'fire:4', 'fire:5'])
            C.paint(C.limb([at(L - 2, -3), at(L + 2, -3.5), at(L + 4, -1)], [1.0, 1.0, 0.8]), WOOD, steps=[2, 3], mix=0.0)
            C.paint(C.limb([at(L - 2, 3), at(L + 2, 3.5), at(L + 4, 1)], [1.0, 1.0, 0.8]), WOOD, steps=[2, 3], mix=0.0)
            C.flat(C.ell(*at(L + 2), 3.4 + lit * 1.5, 3.4 + lit * 1.5), O, 2, glow=True); C.flat(C.ell(*at(L + 2, -0.6), 1.6 + lit, 1.6 + lit), O, 4, glow=True)
        elif kind == 'scythe':
            pts = [at(L)] + [at(L - k * 1.2 - k * k * 0.25, k * 2.6) for k in range(1, 8)]
            C.paint(C.limb(pts, [2.2, 2.2, 2.0, 1.8, 1.5, 1.2, 0.8, 0.4]), METAL, steps=[2, 3, 4], mix=0.0)
    elif kind in ('sword', 'sword_big', 'cleaver'):
        L = {'sword': 20, 'sword_big': 30, 'cleaver': 18}[kind]; W = {'sword': 1.6, 'sword_big': 2.6, 'cleaver': 4.5}[kind]
        C.paint(C.cap(at(-4), at(2), 1.1), WOOD, steps=[2, 3], mix=0.0)
        C.paint(C.cap(at(2, -3.5 - W * 0.4), at(2, 3.5 + W * 0.4), 1.1), GOLD if kind != 'cleaver' else METAL, steps=[2, 3], mix=0.0)
        if kind == 'cleaver':
            bl = C.poly([at(3, -1), at(L, -1), at(L + 1, 1), at(L - 2, W + 2), at(3, W)])
        else:
            bl = C.poly([at(3, -W * 0.5), at(L, -W * 0.4), at(L + 4, 0), at(L, W * 0.4), at(3, W * 0.5)])
        C.paint(bl, METAL, v=0.5, steps=[3, 4], mix=0.0); C.set(C.cap(at(4, -W * 0.2), at(L, -W * 0.2), 0.5) & bl, 5)
    elif kind in ('bow',):
        bw = [at(0, -14), at(4, -9), at(5, 0), at(4, 9), at(0, 14)]
        C.paint(C.limb(bw, [0.9, 1.3, 1.5, 1.3, 0.9]), WOOD, steps=[2, 3, 4], mix=0.0)
        C.flat(C.cap(at(0, -14), at(-lit * 4, 0), 0.4) | C.cap(at(-lit * 4, 0), at(0, 14), 0.4), R(['ink:0', 'salt:2']), 1)
        if lit > 0.3: C.paint(C.cap(at(-lit * 4, 0), at(14, 0), 0.6), WOOD, steps=[3], mix=0.0); blade(C, METAL, at(13), at(17), 1.2, glint=False)
    elif kind == 'sling':
        C.paint(C.limb([at(0), at(6, 0), at(10, -3)], [1.0, 1.0, 0.8]) | C.cap(at(6, 0), at(10, 3), 0.8), WOOD, steps=[2, 3], mix=0.0)
        C.flat(C.cap(at(10, -3), at(6 - lit * 4, 0), 0.4) | C.cap(at(6 - lit * 4, 0), at(10, 3), 0.4), R(['ink:0', 'leather:2']), 1)
        C.paint(C.ell(*at(6 - lit * 4, 0), 1.8, 1.8), R(['ink:0', 'stone:1', 'stone:3', 'stone:4']), steps=[1, 2, 3], mix=0.0)


def head(C, cfg, hc, view, hurt, k, face_t=0.0):
    rc = cfg['race']; SK = R(SKIN[rc]); GL = R(['ink:0'] + ['%s:%d' % (cfg['glow'], i) for i in range(5)]) if cfg['glow'] != 'fire' else R(['ember:0', 'fire:1', 'fire:2', 'fire:3', 'fire:4', 'fire:5'])
    HC = ramp_of(cfg['hatc']); x = cfg.get('x', [])
    side = view == 'side'; back = view == 'back'
    r = 8.6 * k if rc not in ('troll',) else 8.0 * k
    fx = 1 if side else 0
    # ears (behind the head)
    if rc in ('goblin', 'hob', 'ghoul'):
        el = 10 if rc == 'goblin' else (7 if rc == 'hob' else 9)
        for sgn in ((-1,) if side else (-1, 1)):
            if side: b = (hc[0] - r * 0.4, hc[1]); t = (hc[0] - r * 0.4 - el * k, hc[1] - 4)
            else: b = (hc[0] + sgn * r * 0.8, hc[1]); t = (hc[0] + sgn * (r + el) * k * 0.95, hc[1] - 3)
            C.paint(C.tri(add(b, (0, -3)), add(b, (0, 3)), t), SK, steps=[2, 3] if not back else [1, 2], mix=0.0)
            C.set(C.tri(add(b, (0, -1)), add(b, (0, 1.5)), lerp(b, t, 0.7)), 1, SK)
    if rc == 'lizard':
        hd = C.blob([add(hc, p) for p in ((-r, 2), (-r * 0.6, -r * 0.8), (r * 0.4, -r * 0.9), (r * 1.5 * fx + r * 0.4 * (1 - fx), -r * 0.2), (r * 1.4 * fx + r * 0.6 * (1 - fx), r * 0.6), (-r * 0.4, r * 0.8))], 1)
    elif rc == 'troll':
        hd = C.blob([add(hc, p) for p in ((-r, r * 0.4), (-r * 0.8, -r * 0.6), (0, -r * 0.9), (r * 0.9, -r * 0.4), (r * 1.1, r * 0.6), (r * 0.6, r * 1.1), (-r * 0.4, r * 1.0))], 1)
    else:
        hd = C.ell(hc[0], hc[1], r, r * 0.92)
    C.paint(hd, SK, steps=[1, 2, 3, 4], mix=0.4)
    if rc == 'bone':
        if not back:
            for dx in ((2, 7) if side else (-3.5, 3.5)):
                C.flat(C.ell(hc[0] + dx, hc[1], 2.2, 2.4) & hd, R(['ink:0']), 0)
                C.flat(C.ell(hc[0] + dx, hc[1], 1.0, 1.0) & hd, GL, 4, glow=True)
            for t_ in range(-3, 4, 2): C.set(C.cap((hc[0] + (4 if side else 0) + t_, hc[1] + 5), (hc[0] + (4 if side else 0) + t_, hc[1] + 7), 0.4) & hd, 0, SK)
    elif rc == 'straw':
        for a_ in range(3): C.set(C.cap((hc[0] - r, hc[1] - 4 + a_ * 4), (hc[0] + r, hc[1] - 4 + a_ * 4), 0.4) & hd, 2, SK)
        if not back:
            for dx in ((3, 8) if side else (-4, 4)):
                C.flat(C.poly([(hc[0] + dx - 2, hc[1] - 2), (hc[0] + dx + 2, hc[1] - 2), (hc[0] + dx, hc[1] + 1.5)]) & hd, GL, 3, glow=True)
            mx = hc[0] + (5 if side else 0)
            C.flat(C.cap((mx - 4, hc[1] + 4), (mx + 4, hc[1] + 4.5), 0.7) & hd, R(['ink:0']), 0)
            for t_ in range(-3, 5, 2): C.set(C.cap((mx + t_, hc[1] + 2.8), (mx + t_, hc[1] + 6), 0.3) & hd, 0, SK)
    elif not back:
        # face: eyes glowing, a nose, a mouth with teeth or tusks
        ex = [(hc[0] + 3.5 * k, hc[1] - 1)] if side else [(hc[0] - 3.4 * k, hc[1] - 1), (hc[0] + 3.4 * k, hc[1] - 1)]
        for i, (ex_, ey_) in enumerate(ex):
            if 'eyepatch' in x and (i == 0 if side else i == 1):
                C.flat(C.ell(ex_, ey_, 2.4, 2.0), R(['ink:0']), 0); C.flat(C.cap((hc[0] - r, ey_ - 4), (hc[0] + r, ey_ + 2), 0.5) & hd, R(['ink:0']), 0); continue
            C.set(C.ell(ex_, ey_ - 1.8, 2.8, 0.9) & hd, 1, SK)      # a heavy brow
            if 'goggles' in x:
                C.flat(C.ell(ex_, ey_, 2.6, 2.4), METAL, 2); C.flat(C.ell(ex_, ey_, 1.6, 1.4), GL, 3, glow=True); continue
            if hurt: C.flat(C.cap((ex_ - 1.5, ey_), (ex_ + 1.5, ey_ + 0.4), 0.5), SK, 0); continue
            C.flat(C.ell(ex_, ey_, 1.7, 1.3), GL, 3, glow=True); C.flat(C.ell(ex_ - 0.4, ey_ - 0.3, 0.6, 0.6), GL, 4, glow=True)
        if rc in ('goblin', 'ghoul', 'hob'):
            nl = (5 if rc == 'goblin' else 3) * k
            if side: nose = C.tri((hc[0] + r * 0.6, hc[1] - 1), (hc[0] + r * 0.6, hc[1] + 3), (hc[0] + r * 0.6 + nl, hc[1] + 2.5))
            else: nose = C.tri((hc[0] - 1.6, hc[1] + 0), (hc[0] + 1.6, hc[1] + 0), (hc[0], hc[1] + 3.5))
            C.paint(nose, SK, steps=[2, 3], mix=0.0)
        mx = hc[0] + (r * 0.45 if side else 0); my = hc[1] + r * 0.5
        mw = 3.2 * k if side else 4.2 * k
        mo = C.poly([(mx - mw, my), (mx + mw, my - 0.5), (mx + mw * 0.8, my + 2), (mx - mw * 0.8, my + 2)]) & hd
        C.flat(mo, R(['ink:0']), 0)
        for t_ in np.linspace(-mw * 0.7, mw * 0.7, 3): C.flat(C.tri((mx + t_ - 0.7, my), (mx + t_ + 0.7, my), (mx + t_, my + 1.4)) & mo, TOOTH, 2)
        if 'tusks' in x or rc == 'troll':
            for s_ in ((1,) if side else (-1, 1)):
                b = (mx + s_ * mw * 0.8 * (1 if not side else 1), my + 1.5); blade(C, TOOTH, b, add(b, (s_ * 0.8, -4.5 * k)), 1.0, glint=False)
        if 'beard' in x:
            bd = C.blob([(mx - mw - 2, my + 1), (mx + mw + 1, my + 1), (mx + 1, my + 9 * k), (mx - 2, my + 8 * k)], 1)
            C.paint(bd, R(['ink:0', 'hair_gray:0', 'hair_gray:1', 'hair_gray:2', 'hair_gray:3']), steps=[1, 2, 3], mix=0.2)
    if 'hair' in x:
        hr = C.blob([add(hc, p) for p in ((-r, -2), (-r * 0.6, -r - 2), (r * 0.6, -r - 2), (r, -2), (r * 0.4, -r * 0.5), (-r * 0.4, -r * 0.5))], 1)
        C.paint(hr, R(['ink:1', 'snow:1', 'snow:3', 'snow:5', 'snow:7']), steps=[1, 2, 3], mix=0.2)
    if 'braids' in x:
        for s_ in ((-1,) if side else (-1, 1)):
            C.paint(C.limb([(hc[0] + s_ * r * 0.7, hc[1]), (hc[0] + s_ * r * 0.9, hc[1] + 8), (hc[0] + s_ * r * 0.8, hc[1] + 14)], [1.6, 1.4, 1.0]), R(['ink:0', 'hair_black:1', 'hair_black:2', 'hair_black:3']), steps=[1, 2, 3], mix=0.0)
    hat(C, cfg, hc, r, view, HC, GL, k)
    return hd


def hat(C, cfg, hc, r, view, HC, GL, k):
    h = cfg['hat']; side = view == 'side'; back = view == 'back'; f = 1 if side else 0
    top = (hc[0], hc[1] - r * 0.6)
    if h == 'none': return
    if h in ('hood', 'hood_tall'):
        tall = 10 if h == 'hood_tall' else 4
        m = C.blob([(hc[0] - r - 2, hc[1] + r * 0.9), (hc[0] - r - 2, hc[1] - r * 0.4), (hc[0] - 3 - f * 3, hc[1] - r - 3 - tall), (hc[0] + r * 0.6, hc[1] - r - 1), (hc[0] + r + 2 - f * 2, hc[1] - 2), (hc[0] + r + 1, hc[1] + r * 0.9)], 1)
        if not back: m &= ~C.ell(hc[0] + f * 4, hc[1] + 1, r * 0.8, r * 0.8)
        C.paint(m, HC, steps=[1, 2, 3], mix=0.4)
        if not back: C.set(C.ell(hc[0] + f * 4, hc[1] + 0, r * 0.95, r * 0.95) & C.op & ~m & (C.yy < hc[1] - 1), 1)   # shadow of the hood on the face
    elif h in ('helm', 'miner', 'horned'):
        m = C.blob([(hc[0] - r - 1, hc[1] - 1), (hc[0] - r * 0.7, hc[1] - r - 1), (hc[0] + r * 0.7, hc[1] - r - 1), (hc[0] + r + 1, hc[1] - 1)], 1)
        C.paint(m, HC, steps=[1, 2, 3, 4], mix=0.3); C.paint(C.cap((hc[0] - r - 1.5, hc[1] - 1), (hc[0] + r + 1.5, hc[1] - 1), 1.2), HC, steps=[2, 3], mix=0.0)
        if h == 'miner':
            lp = (hc[0] + f * 4, hc[1] - r + 1); C.paint(C.ell(*lp, 2.4, 2.2), GOLD, steps=[2, 3], mix=0.0); C.flat(C.ell(*lp, 1.3, 1.2), GL, 4, glow=True)
            if 'crystal' in cfg.get('x', []): blade(C, R(['ink:0', 'crystal_blue:0', 'crystal_blue:1', 'crystal_blue:2', 'crystal_blue:3', 'crystal_blue:4']), (hc[0] - 2, hc[1] - r), (hc[0] - 4, hc[1] - r - 7), 1.8)
        if h == 'horned':
            for s_ in ((-1, 1)):
                b = (hc[0] + s_ * r * 0.7 - f * 2, hc[1] - r * 0.7)
                hn = C.limb([b, add(b, (s_ * 5 * k, -4 * k)), add(b, (s_ * 6 * k, -11 * k))], [2.2, 1.6, 0.5]); C.paint(hn, BONE, steps=[2, 3, 4], mix=0.0)
        if 'plume' in cfg.get('x', []):
            C.paint(C.limb([(hc[0], hc[1] - r - 1), (hc[0] - 5, hc[1] - r - 6), (hc[0] - 12, hc[1] - r - 3)], [2.0, 2.4, 1.0]), c('cloth_red'), steps=[2, 3, 4], mix=0.0)
    elif h == 'fur' or h == 'fur_horned':
        m = C.blob([(hc[0] - r - 3, hc[1] + 3), (hc[0] - r - 2, hc[1] - r * 0.6), (hc[0], hc[1] - r - 3), (hc[0] + r + 2, hc[1] - r * 0.6), (hc[0] + r + 3, hc[1] + 3), (hc[0] + r, hc[1] - 1), (hc[0] - r, hc[1] - 1)], 1)
        C.paint(m, HC, steps=[1, 2, 3, 4], mix=0.3)
        for t_ in range(6): C.set(C.cap((hc[0] - r + t_ * r * 0.4, hc[1] - 2), (hc[0] - r + t_ * r * 0.4 + 1, hc[1] - 5), 0.4) & m, 1)
        if h == 'fur_horned':
            for s_ in (-1, 1):
                b = (hc[0] + s_ * r * 0.8, hc[1] - r * 0.5)
                C.paint(C.limb([b, add(b, (s_ * 6, -3)), add(b, (s_ * 9, -9))], [2.4, 1.8, 0.6]), BONE, steps=[2, 3, 4], mix=0.0)
        if cfg['hatc'] == 'fur_fox':
            C.paint(C.limb([(hc[0] - r, hc[1] - 2), (hc[0] - r - 4, hc[1] + 6), (hc[0] - r - 2, hc[1] + 14)], [2.6, 2.4, 1.2]), HC, steps=[2, 3, 4], mix=0.0)
            C.set(C.ell(hc[0] - r - 2, hc[1] + 13, 1.6, 1.8), 4)
    elif h == 'tricorn':
        m = C.poly([(hc[0] - r - 6, hc[1] - r * 0.4), (hc[0] - 2, hc[1] - r - 6), (hc[0] + r + 6, hc[1] - r * 0.5), (hc[0] + r * 0.6, hc[1] - r * 0.4 + 1), (hc[0] - r * 0.6, hc[1] - r * 0.3 + 1)])
        C.paint(m, HC, steps=[1, 2, 3], mix=0.3); C.paint(C.cap((hc[0] - r - 5, hc[1] - r * 0.4), (hc[0] + r + 5, hc[1] - r * 0.5), 0.8), GOLD, steps=[2, 3], mix=0.0)
        if not back: C.paint(C.ell(hc[0] - 1, hc[1] - r - 1, 2, 1.8), BONE, steps=[3, 4], mix=0.0)
    elif h == 'bandana':
        m = C.blob([(hc[0] - r - 1, hc[1] - 1), (hc[0] - r * 0.6, hc[1] - r - 1), (hc[0] + r * 0.6, hc[1] - r - 1), (hc[0] + r + 1, hc[1] - 2)], 1)
        C.paint(m, HC, steps=[1, 2, 3], mix=0.3)
        C.paint(C.limb([(hc[0] - r, hc[1] - 3), (hc[0] - r - 4, hc[1] - 1), (hc[0] - r - 6, hc[1] + 3)], [1.6, 1.2, 0.6]), HC, steps=[2, 3], mix=0.0)
        for t_ in range(3): C.set(C.ell(hc[0] - 4 + t_ * 4, hc[1] - r * 0.6, 0.8, 0.8) & m, 4)
    elif h == 'crown' or h == 'bone_crown':
        band = C.poly([(hc[0] - r * 0.8, hc[1] - r * 0.5), (hc[0] + r * 0.8, hc[1] - r * 0.5), (hc[0] + r * 0.8, hc[1] - r * 0.9), (hc[0] - r * 0.8, hc[1] - r * 0.9)])
        C.paint(band, HC, steps=[2, 3], mix=0.0)
        for t_ in (-0.7, -0.25, 0.25, 0.7): blade(C, HC, (hc[0] + t_ * r, hc[1] - r * 0.8), (hc[0] + t_ * r * 1.15, hc[1] - r - 5 - (2 if abs(t_) < 0.5 else 0)), 1.4)
    elif h == 'witch':
        brim = C.ell(hc[0] + f * 1, hc[1] - r * 0.6, r + 6, 2.4); C.paint(brim, HC, steps=[1, 2], mix=0.0)
        cone = C.poly([(hc[0] - r * 0.7, hc[1] - r * 0.6), (hc[0] + r * 0.7, hc[1] - r * 0.6), (hc[0] - 2, hc[1] - r - 12), (hc[0] - 8, hc[1] - r - 16)])
        C.paint(cone, HC, steps=[1, 2, 3], mix=0.3); C.paint(C.cap((hc[0] - r * 0.7, hc[1] - r * 0.8), (hc[0] + r * 0.7, hc[1] - r * 0.8), 1.0), c('cloth_purple'), steps=[2, 3], mix=0.0)
    elif h == 'wide':
        brim = C.ell(hc[0] + f, hc[1] - r * 0.55, r + 8, 2.8); C.paint(brim, HC, steps=[1, 2, 3], mix=0.0)
        cr = C.ell(hc[0], hc[1] - r * 0.9, r * 0.75, r * 0.5); C.paint(cr, HC, steps=[2, 3], mix=0.2)
        C.set(C.ell(hc[0], hc[1] + 0, r, r * 0.4) & C.op & ~brim & ~cr & (C.yy < hc[1] - 1), 1)
    elif h == 'cap':
        m = C.blob([(hc[0] - r - 1, hc[1] - 2), (hc[0] - r * 0.5, hc[1] - r - 4), (hc[0] + r * 0.4, hc[1] - r - 3), (hc[0] + r + 1, hc[1] - 3)], 1)
        C.paint(m, HC, steps=[1, 2, 3, 4], mix=0.3)
    elif h in ('shroom', 'shroom_small'):
        w_ = r + (8 if h == 'shroom' else 4); hh = 9 if h == 'shroom' else 6
        m = C.blob([(hc[0] - w_, hc[1] - r * 0.5), (hc[0] - w_ * 0.6, hc[1] - r - hh * 0.7), (hc[0], hc[1] - r - hh), (hc[0] + w_ * 0.6, hc[1] - r - hh * 0.7), (hc[0] + w_, hc[1] - r * 0.5)], 2)
        C.paint(m, HC, steps=[1, 2, 3, 4], mix=0.3)
        for (dx, dy) in ((-0.5, -0.6), (0.2, -0.8), (0.6, -0.5), (-0.1, -0.4)):
            C.paint(C.ell(hc[0] + dx * w_, hc[1] - r + dy * hh, 1.6, 1.2), R(['ink:1', 'salt:1', 'salt:2', 'salt:4']), steps=[2, 3], mix=0.0)
        C.flat(C.cap((hc[0] - w_ + 2, hc[1] - r * 0.5 + 1), (hc[0] + w_ - 2, hc[1] - r * 0.5 + 1), 0.5) & ~C.op.copy(), GL, 2, glow=True)
    elif h == 'turban':
        m = C.blob([(hc[0] - r - 2, hc[1] - 1), (hc[0] - r - 1, hc[1] - r - 2), (hc[0], hc[1] - r - 6), (hc[0] + r + 1, hc[1] - r - 2), (hc[0] + r + 2, hc[1] - 1)], 2)
        C.paint(m, HC, steps=[1, 2, 3, 4], mix=0.3)
        for t_ in range(3): C.set(C.cap((hc[0] - r, hc[1] - 2 - t_ * 3), (hc[0] + r, hc[1] - 4 - t_ * 3), 0.4) & m, 1)
        if not back: C.paint(C.ell(hc[0] + f * 3, hc[1] - r + 1, 2.2, 2.4), c('magic_red'), steps=[2, 3], mix=0.0)
    elif h == 'feather':
        C.paint(C.cap((hc[0] - r, hc[1] - r * 0.5), (hc[0] + r, hc[1] - r * 0.5), 1.4), HC, steps=[2, 3], mix=0.0)
        for t_, ln in ((-0.6, 10), (-0.2, 13), (0.25, 9)):
            b = (hc[0] + t_ * r, hc[1] - r * 0.6); tp = add(b, (-3 + t_ * 4, -ln))
            C.paint(C.limb([b, lerp(b, tp, 0.5), tp], [1.0, 1.8, 0.6]), R(['ink:0', 'cloth_white:1', 'cloth_white:2', 'cloth_white:3', 'cloth_white:4']), steps=[2, 3, 4], mix=0.0)
            C.set(C.cap(lerp(b, tp, 0.75), tp, 0.8), 1)
    elif h == 'skull':
        m = C.blob([(hc[0] - r - 1, hc[1]), (hc[0] - r, hc[1] - r - 1), (hc[0] + r * 0.4, hc[1] - r - 3), (hc[0] + r + 3 + f * 4, hc[1] - r * 0.6), (hc[0] + r + 2 + f * 2, hc[1] - 1)], 1)
        C.paint(m, BONE, steps=[2, 3, 4], mix=0.3)
        if not back:
            for dx in ((2, 7) if side else (-3, 3)): C.flat(C.ell(hc[0] + dx, hc[1] - r * 0.55, 1.6, 1.4) & m, R(['ink:0']), 0)
        for s_ in (-1, 1):
            b = (hc[0] + s_ * r * 0.6, hc[1] - r * 0.8); C.paint(C.limb([b, add(b, (s_ * 3, -6)), add(b, (s_ * 7, -8))], [1.8, 1.2, 0.5]), BONE, steps=[2, 3], mix=0.0)
    elif h == 'mask':
        if not back:
            m = C.blob([(hc[0] - r * 0.8 + f * 3, hc[1] - r * 0.8), (hc[0] + r * 0.8 + f * 3, hc[1] - r * 0.8), (hc[0] + r * 0.8 + f * 3, hc[1] + r * 0.4), (hc[0] + f * 3, hc[1] + r)], 1)
            C.paint(m, BONE, steps=[2, 3, 4], mix=0.3)
            for dx in ((0, 6) if side else (-3.5, 3.5)):
                C.flat(C.ell(hc[0] + dx + (f * 2 if side else 0), hc[1] - 1, 1.8, 1.4) & m, R(['ink:0']), 0); C.flat(C.ell(hc[0] + dx + (f * 2 if side else 0), hc[1] - 1, 0.8, 0.8), GL, 4, glow=True)
        for t_ in (-0.6, 0, 0.6): blade(C, BONE, (hc[0] + t_ * r, hc[1] - r * 0.7), (hc[0] + t_ * r * 1.5, hc[1] - r - 7), 1.4)
    elif h == 'fin':
        crest = C.poly([(hc[0] - r * 0.9, hc[1] - r * 0.3), (hc[0] - r * 0.6, hc[1] - r - 7), (hc[0] + r * 0.3, hc[1] - r - 3), (hc[0] + r * 0.4, hc[1] - r * 0.6)])
        C.paint(crest, HC, steps=[2, 3, 4], mix=0.0)
        for t_ in range(3): C.set(C.cap((hc[0] - r * 0.7 + t_ * 3, hc[1] - r * 0.4), (hc[0] - r * 0.6 + t_ * 3, hc[1] - r - 5 + t_), 0.4) & crest, 1)


def draw(cfg, view='side', pose='idle', ph=0.0, bob=0.0, hurt=False):
    C = Canvas(S); rc = cfg['race']; k = cfg.get('k', 1.0); x = cfg.get('x', [])
    SK = R(SKIN[rc]); CO = ramp_of(cfg['coat']); GL = R(['ink:0'] + ['%s:%d' % (cfg['glow'], i) for i in range(5)]) if cfg['glow'] != 'fire' else R(['ember:0', 'fire:1', 'fire:2', 'fire:3', 'fire:4', 'fire:5'])
    side = view == 'side'; back = view == 'back'; front = view == 'front'
    fat = cfg.get('fat', False); long_ = 'long' in x; hunch = 2.5 if 'hunch' in x else 0
    leg = 14 * k; tor = 18 * k; bw = (9.5 if not fat else 12) * k
    lean = {'idle': 0, 'walk': 0.04, 'wind': -0.12, 'wind2': -0.2, 'strike': 0.22, 'follow': 0.12, 'hurt': -0.25}[pose]
    cx = 40.0 if view == 'side' else 48.0; hip = (cx, G - leg + bob)
    P = lambda o: add(hip, rot(o, -lean))
    sh = P((0, -tor)); neck = P((hunch, -tor - 1))
    C.body_light(C.ell(cx, hip[1] - tor / 2, bw + 4, tor), flat=0.3, top=0.3)
    sw = math.sin(ph) * 5 if pose == 'walk' else (4 if pose in ('strike', 'follow') else (-2 if pose == 'hurt' else 1.5))
    # cape behind
    CAPE = c('cloth_red' if cfg['coat'] != 'cloth_red' else 'cloth_black')
    def cape_square(over):
        """1.0.1: seen from the front or behind the cape hangs straight down the back, wider than the body at its hem."""
        cp = C.blob([add(sh, (-bw - 1, 0)), add(sh, (bw + 1, 0)), (cx + bw + 6, G - 7), (cx - bw - 6, G - 7)], 1)
        for t_ in range(6): cp |= C.tri((cx - bw - 6 + t_ * (2 * bw + 12) / 6, G - 8), (cx - bw - 6 + (t_ + 0.7) * (2 * bw + 12) / 6, G - 8), (cx - bw - 5 + (t_ + 0.4) * (2 * bw + 12) / 6, G - 4))
        cp &= (C.yy < G)
        C.paint(cp, CAPE, steps=[1, 2, 3] if not over else [1, 2, 3, 4], mix=0.4)
        if over:                                                      # its folds
            for t_ in (-0.5, 0, 0.5): C.set(C.cap(add(sh, (t_ * bw, 3)), (cx + t_ * (bw + 6), G - 9), 0.5) & cp, 1, CAPE)
    if 'cape' in x and side:
        cp = C.blob([add(sh, (-bw, 0)), add(sh, (bw * 0.6, -1)), (cx + 2 - lean * 20, G - 6), (cx - bw - 10 - abs(sw), G - 8)], 1)
        for t_ in range(4): cp |= C.tri((cx - bw - 8 + t_ * 5, G - 9), (cx - bw - 4 + t_ * 5, G - 9), (cx - bw - 6 + t_ * 5, G - 4))
        C.paint(cp & (C.yy < G), CAPE, steps=[1, 2, 3], mix=0.4)
    elif 'cape' in x and front: cape_square(False)
    if 'tail' in x:
        C.paint(C.limb([P((-4, -2)), (cx - 16, G - 6), (cx - 26, G - 3 - math.sin(ph) * 2)], [3.6, 2.4, 0.8]), SK, steps=[1, 2, 3], mix=0.3)
    # far arm
    hand_f = {'idle': P((-6, -4)), 'walk': P((-6 - sw, -4)), 'wind': P((-10, -8)), 'wind2': P((-12, -10)), 'strike': P((6, -8)), 'follow': P((4, -4)), 'hurt': P((-10, -12))}[pose]
    if not front:
        C.paint(C.limb([add(sh, (-2, 2)), lerp(add(sh, (-2, 2)), hand_f, 0.5), hand_f], [2.6 * k, 2.2 * k, 2.0 * k]), CO, steps=[1, 2], mix=0.2)
        C.paint(C.ell(*hand_f, 2.2 * k, 2.0 * k), SK, steps=[1, 2], mix=0.0)
    # legs
    legsets = [(-1, True), (1, False)] if side else [(-1, False), (1, False)]
    for sgn, far in legsets:
        if not side: hp = (cx + sgn * bw * 0.45, hip[1]); ft = (hp[0] + sgn * 1, G - 2 - (max(0, math.sin(ph + (sgn > 0) * 3.1)) * 2 if pose == 'walk' else 0))
        else: hp = P((sgn * 2, 0)); ft = (hp[0] + (sw if not far else -sw), G - 2 - (max(0, math.sin(ph + (0 if far else 3.1))) * 2.5 if pose == 'walk' else 0))
        kn = lerp(hp, ft, 0.5); kn = (kn[0] + 2, kn[1])
        lm = C.limb([hp, kn, ft], [3.4 * k, 3.0 * k, 2.8 * k]) & (C.yy < G)
        C.paint(lm, c('cloth_black') if rc != 'straw' else SK, steps=[1, 2] if far else [1, 2, 3], mix=0.2)
        boot = C.blob([(ft[0] - 3 * k, G), (ft[0] - 3 * k, ft[1] - 3), (ft[0] + 2, ft[1] - 3), (ft[0] + 4.5 * k * (1 if side else 0.6), G)], 1) & (C.yy < G)
        C.paint(boot, R(['ink:0', 'leather:0', 'leather:1', 'leather:2']), steps=[1, 2] if far else [1, 2, 3], mix=0.0)
    # torso: tunic or robe, belt, apron, extras
    bl = (C.yy - hip[1]);
    tp = [add(sh, (-bw * 0.9, 1)), add(sh, (bw * 0.9, 0)), P((bw * (1.05 if not fat else 1.25), -tor * 0.4)), P((bw * 0.9, 3 + (12 if long_ else 0))), P((-bw * 0.9, 3 + (12 if long_ else 0))), P((-bw * (1.0 if not fat else 1.2), -tor * 0.4))]
    tm = C.blob(tp, 2) & (C.yy < G)
    if long_:
        for t_ in range(5): tm |= C.tri(P((-bw * 0.9 + t_ * bw * 0.45, 14)), P((-bw * 0.7 + t_ * bw * 0.45, 14)), P((-bw * 0.8 + t_ * bw * 0.45, 17))) & (C.yy < G)
    C.paint(tm, CO, steps=[1, 2, 3, 4], mix=0.5)
    C.set(C.cap(add(sh, (0, 2)), P((0, 2)), 0.5) & tm, 1, CO) if not back else None
    if 'cape' in x and back: cape_square(True)
    if 'apron' in x and not back:
        ap = C.poly([P((-bw * 0.5 + 2, -tor * 0.55)), P((bw * 0.7 + 1, -tor * 0.55)), P((bw * 0.8, 8)), P((-bw * 0.3, 8))]) & C.ell(cx, hip[1], 30, 30)
        C.paint(ap, R(['ink:0', 'cloth_white:1', 'cloth_white:2', 'cloth_white:3', 'cloth_white:4']) if cfg['coat'] != 'cloth_white' else c('leather'), steps=[1, 2, 3], mix=0.3)
    if 'belt' in x or fat or True:
        C.paint(C.cap(P((-bw - 1, -2)), P((bw + 1, -2)), 1.3) & (tm | C.op), R(['ink:0', 'leather:0', 'leather:1', 'leather:2']), steps=[1, 2], mix=0.0, edge=False)
        C.paint(C.ell(*P((2 if side else 0, -2)), 1.8, 1.5), GOLD, steps=[2, 3], mix=0.0)
    if 'gold' in x and not back:
        for t_ in range(5): C.flat(C.ell(*lerp(add(sh, (-bw * 0.6, 2)), add(sh, (bw * 0.6, 2)), t_ / 4.0), 1.2, 1.2) & tm, GOLD, 3 + (t_ % 2))
    if 'necklace' in x and not back:
        for t_ in range(5):
            p = lerp(add(sh, (-bw * 0.6, 2)), add(sh, (bw * 0.6, 2)), t_ / 4.0); p = (p[0], p[1] + 2.5 * math.sin(t_ / 4.0 * math.pi))
            blade(C, TOOTH, p, add(p, (0, 3)), 0.9, glint=False)
    if 'rope' in x:
        C.paint(C.ell(*P((-bw * 0.4, -tor * 0.5)), 5, 4.2) & ~C.ell(*P((-bw * 0.4, -tor * 0.5)), 3, 2.4), R(['ink:0', 'straw:0', 'straw:1', 'straw:2']), steps=[1, 2, 3], mix=0.0)
    if 'quiver' in x:
        q0 = add(sh, (-bw * 0.6 - 1, 0)); C.paint(C.cap(q0, add(q0, (-5, 13)), 2.6), c('leather'), steps=[1, 2, 3], mix=0.0)
        for t_ in range(3): blade(C, R(['ink:0', 'cloth_red:1', 'cloth_red:2', 'cloth_white:3']), add(q0, (-t_ * 1.5, 0)), add(q0, (-t_ * 1.5 + 1, -5)), 1.2, glint=False)
    if 'pauldrons' in x or 'thorns' in x:
        for s_ in ((-1, 1) if not side else (1,)):
            pp = add(sh, (s_ * bw * 0.8, 1)); pd = C.ell(*pp, 4.6 * k, 3.6 * k)
            C.paint(pd, METAL if 'thorns' not in x else R(['ink:0', 'bark:0', 'bark:1', 'bark:2', 'bark:3']), steps=[2, 3, 4], mix=0.3)
            if 'thorns' in x:
                for t_ in range(3): blade(C, R(['ink:0', 'bark:1', 'bark:2', 'bark:3', 'bark:4']), add(pp, (-3 + t_ * 3, -2)), add(pp, (-4 + t_ * 3.5, -7)), 1.0, glint=False)
    if 'shrooms' in x:
        for t_ in range(3):
            p = add(sh, (-bw * 0.6 + t_ * 4, 2 - t_)); C.paint(C.ell(p[0], p[1] - 2, 2.6, 1.6), c('petal_violet'), steps=[2, 3], mix=0.0)
            C.flat(C.ell(p[0], p[1] - 2.5, 0.8, 0.5), GL, 4, glow=True)
    # head
    hc = add(neck, (1.5 * (1 if side else 0) + hunch, -8.5 * k)) if pose != 'hurt' else add(neck, (-2, -8 * k))
    head(C, cfg, hc, view, hurt or pose == 'hurt', k)
    if 'spider' in x:
        sp = add(sh, (bw * 0.6, -3)); C.paint(C.ell(*sp, 3.2, 2.6), CROW, steps=[1, 2, 3], mix=0.0)
        for t_ in range(4): C.paint(C.limb([sp, add(sp, (-4 + t_ * 2.6, -3)), add(sp, (-5 + t_ * 3.2, 1))], [0.5, 0.5, 0.4]), CROW, steps=[1, 2], mix=0.0)
        C.flat(C.ell(sp[0] + 1, sp[1] - 0.5, 0.6, 0.6), c('magic_red'), 3, glow=True)
    if 'crow' in x:
        b = add(sh, (-bw * 0.5, -2)); C.paint(C.ell(b[0], b[1] - 3, 3.4, 2.8), CROW, steps=[1, 2, 3], mix=0.0)
        C.paint(C.ell(b[0] + 2.5, b[1] - 6, 2.0, 1.8), CROW, steps=[1, 2, 3], mix=0.0)
        C.flat(C.tri((b[0] + 4, b[1] - 6.5), (b[0] + 4, b[1] - 5), (b[0] + 6.5, b[1] - 6)), R(['straw:2']), 0); C.flat(C.ell(b[0] + 3, b[1] - 6.5, 0.5, 0.5), GL, 4, glow=True)
    if 'lantern' in x:
        lp = P((-bw - 2, -4)); C.paint(C.cap(add(lp, (0, -5)), lp, 0.5), METAL, steps=[2], mix=0.0)
        C.paint(C.poly([add(lp, (-2.5, 0)), add(lp, (2.5, 0)), add(lp, (2, 6)), add(lp, (-2, 6))]), METAL, steps=[1, 2], mix=0.0)
        C.flat(C.ell(lp[0], lp[1] + 3, 1.6, 2.0), R(['ember:0', 'fire:2', 'fire:3', 'fire:4', 'fire:5']), 3, glow=True)
    # near arm and weapon
    wpn = cfg['wpn']; ranged = wpn in RANGED
    if front or back:
        hand = (cx - bw - 4, hip[1] - 4); ang = 0.05 if wpn not in ('bow',) else 0.0      # 1.0.1: the weapon in the right hand, as side on: our left as they face us
        if back: hand = (cx + bw + 4, hip[1] - 4)
        weapon(C, wpn, hand, ang if wpn != 'bow' else 1.57, cfg, GL, lit=0.0)
        for s_ in (-1, 1):
            hd_ = (cx + s_ * (bw + 4), hip[1] - 4)
            C.paint(C.limb([add(sh, (s_ * bw * 0.8, 2)), hd_], [2.8 * k, 2.2 * k]), CO, steps=[1, 2, 3], mix=0.2)
            C.paint(C.ell(*hd_, 2.4 * k, 2.2 * k), SK, steps=[1, 2, 3], mix=0.0)
    else:
        if ranged:
            hand, ang, lit = {'idle': (P((9, -9)), 0.15, 0.0), 'walk': (P((9 + sw * 0.3, -9)), 0.2, 0.0), 'wind': (P((10, -16)), 1.2, 0.6),
                              'wind2': (P((9, -18)), 1.1, 1.0), 'strike': (P((14, -14)), 1.35, 0.3), 'follow': (P((12, -10)), 1.2, 0.2), 'hurt': (P((4, -6)), -0.4, 0.0)}[pose]
            if wpn == 'bow': ang = ang - 1.57 + 1.57 if pose in ('wind', 'wind2', 'strike', 'follow') else 0.0
            if wpn == 'bow' and pose in ('wind', 'wind2', 'strike', 'follow'): ang = 1.57
        else:
            hand, ang, lit = {'idle': (P((9, -8)), 0.35, 0.0), 'walk': (P((9 + sw * 0.3, -8)), 0.4, 0.0), 'wind': (P((2, -tor - 2)), -0.9, 0.0),
                              'wind2': (P((-1, -tor - 5)), -1.5, 0.0), 'strike': (P((15, -12)), 1.9, 0.0), 'follow': (P((12, -4)), 2.4, 0.0), 'hurt': (P((4, -6)), -0.4, 0.0)}[pose]
        if wpn == 'bow':
            weapon(C, wpn, hand, 1.57, cfg, GL, lit=lit)
        else:
            weapon(C, wpn, hand, ang, cfg, GL, lit=lit if wpn not in ('bow',) else 0.0)
        C.paint(C.limb([add(sh, (2, 2)), lerp(add(sh, (2, 2)), hand, 0.5), hand], [2.8 * k, 2.4 * k, 2.2 * k]), CO, steps=[1, 2, 3], mix=0.2)
        C.paint(C.ell(*hand, 2.4 * k, 2.2 * k), SK, steps=[1, 2, 3], mix=0.0)
        if ranged and wpn == 'staff' and pose in ('strike', 'wind2'):
            tip = (hand[0] + math.sin(ang) * 32, hand[1] - math.cos(ang) * 32)
            for t_ in range(6):
                a_ = t_ * 1.05; C.flat(C.cap(tip, (tip[0] + math.cos(a_) * 7, tip[1] + math.sin(a_) * 7), 0.5) & ~C.op.copy(), GL, 2 + (t_ % 2), glow=True)
    top_light(C, [CO, SK])
    C.op &= (C.yy < G) & (C.xx > 2) & (C.xx < S - 2.5) & (C.yy > 2)        # a weapon swung past the frame's edge is cut there
    return C.image()


def frames(cfg):
    D = lambda **k: draw(cfg, **k)
    return [D(pose='idle'), D(pose='idle', bob=1),
            D(pose='walk', ph=0.0), D(pose='walk', ph=1.57, bob=-1), D(pose='walk', ph=3.14), D(pose='walk', ph=4.71, bob=-1),
            D(pose='wind'), D(pose='strike'), D(pose='hurt', hurt=True), D(pose='wind2'), D(pose='follow'),
            D(view='front', pose='walk', ph=0.0), D(view='front', pose='walk', ph=3.14), D(view='back', pose='walk', ph=0.0), D(view='back', pose='walk', ph=3.14)]


def sheet(frames_):
    out = Image.new('RGBA', (15 * S, S), (0, 0, 0, 0))
    for i, im in enumerate(frames_): out.alpha_composite(im, (i * S, 0))
    return out


if __name__ == '__main__':
    keys = [a for a in sys.argv[1:] if a in CH] or list(CH)
    install = '--install' in sys.argv
    allrows = []
    for key in keys:
        fr = frames(CH[key]); allrows.append(fr)
        ok = check('chief_' + key, [fr], S)
        if install and ok:
            os.makedirs(os.path.join(PROJ, 'assets', 'creatures', 'chiefs'), exist_ok=True)
            sheet(fr).save(os.path.join(PROJ, 'assets', 'creatures', 'chiefs', key + '.png'))
    order = [0, 2, 6, 9, 7, 8, 11, 13]
    out = Image.new('RGBA', (len(order) * S, len(allrows) * S), (78, 96, 70, 255))
    for r, fr in enumerate(allrows):
        for i, f in enumerate(order): out.alpha_composite(fr[f], (i * S, r * S))
    out.resize((out.width * 2, out.height * 2), Image.NEAREST).save('/tmp/r3/chiefs.png')
    print('done', len(keys))
