# 0.92.0 (cards4): the looks (palette sets of a place at an hour) of region 4's card pictures, and how each form re-lights its scene
# (CARD_ART_BRIEFS.md section C): Common and Wildmark as briefed; Pale a brighter, softer version of the scene; Dusk the same scene at
# dusk (underground and night scenes: the same scene with its lights turned lower and cooler); the element forms as briefed with the
# element's air; Gilded at golden hour (underground: lit warm and gold) with gold motes.
# A look: sky bands [(rgb, share)] top to horizon; named colours for the far, middle and near land; the creature's key light, its
# ambient (how dark the shade side is), dl (its light raised or lowered) and rim (the second light: direction and colour or None for
# its own lighter steps).
from art92_cards4_kit import C


def _rim(dx, dy, col=None, up=1): return dict(dx=dx, dy=dy, col=col, up=up)


FROST = {
    'snow': dict(sky=[(C('snow', 2), 0.40), (C('snow', 3), 0.35), (C('snow', 4), 0.25)], far=C('snow', 3), far2=C('snow', 2), mid=C('slate', 4),
                 mid_snow=C('snow', 4), gnd=[C('snow', 4), C('ice', 2), C('ice', 3)], crest=C('snow', 6), shade=C('ice', 1), flake=[C('snow', 6), C('snow', 7)],
                 key=(-0.45, -0.75, 0.50), amb=0.34, dl=0.06, rim=_rim(0.9, -0.3, None, 1)),
    'day': dict(sky=[(C('ice', 2), 0.42), (C('ice', 3), 0.34), (C('ice', 4), 0.24)], far=C('ice', 1), far2=C('slate', 4), mid=C('slate', 2),
                mid_snow=C('snow', 6), gnd=[C('snow', 5), C('snow', 6), C('snow', 7)], crest=C('snow', 7), shade=C('ice', 2), flake=[C('snow', 7), C('foam', 1)],
                cap=C('snow', 7), cap_shade=C('ice', 3), key=(-0.55, -0.70, 0.46), amb=0.26, dl=0.02, rim=_rim(0.9, -0.3, 'light_cool', 1)),
    'gold': dict(sky=[(C('cloth_blue', 4), 0.26), (C('cloth_pink', 4), 0.26), (C('skin_1', 3), 0.24), (C('light_warm', 2), 0.24)], far=C('petal_violet', 3),
                 far2=C('cloth_pink', 3), mid=C('cloth_purple', 2), mid_snow=C('skin_1', 3), gnd=[C('skin_1', 3), C('fur_cream', 3), C('skin_1', 4)],
                 crest=C('fur_cream', 4), shade=C('petal_violet', 3), flake=[C('fur_cream', 4), C('magic_gold', 4)], cap=C('fur_cream', 4), cap_shade=C('cloth_pink', 3),
                 sun=C('fur_cream', 4), key=(-0.88, -0.25, 0.42), amb=0.28, dl=0.04, rim=_rim(-1.0, -0.2, 'light_warm')),
    'night': dict(sky=[(C('cloth_navy', 0), 0.36), (C('cloth_navy', 1), 0.36), (C('cloth_navy', 2), 0.28)], far=C('slate', 1), far2=C('slate', 2), mid=C('ink', 1),
                  mid_snow=C('slate', 3), gnd=[C('slate', 3), C('snow', 1), C('snow', 2)], crest=C('snow', 3), shade=C('slate', 2), flake=[C('snow', 4), C('snow', 5)],
                  cap=C('slate', 4), cap_shade=C('slate', 3), star=[C('snow', 5), C('light_cool', 1), C('snow', 7)], key=(-0.35, -0.80, 0.50), amb=0.20, dl=-0.14,
                  rim=_rim(0.85, -0.45, 'light_cool')),
    'dusk': dict(sky=[(C('adamant', 1), 0.34), (C('adamant', 2), 0.28), (C('cloth_purple', 3), 0.20), (C('cloth_pink', 3), 0.18)], far=C('adamant', 2),
                 far2=C('cloth_purple', 2), mid=C('cloth_navy', 1), mid_snow=C('petal_violet', 3), gnd=[C('ground_crystal', 5), C('ground_crystal', 6), C('ground_crystal', 7)],
                 crest=C('cloth_pink', 4), shade=C('ground_crystal', 4), flake=[C('ground_crystal', 7), C('cloth_pink', 4)], cap=C('cloth_pink', 3), cap_shade=C('petal_violet', 2),
                 star=[C('cloth_pink', 4), C('petal_violet', 4)], key=(-0.90, -0.15, 0.40), amb=0.20, dl=-0.08, rim=_rim(-0.9, -0.3, 'cloth_orange')),
    'clear': dict(sky=[(C('crystal_blue', 1), 0.38), (C('crystal_blue', 2), 0.34), (C('mithril', 4), 0.28)], far=C('ice', 1), far2=C('slate', 4), mid=C('slate', 2),
                  mid_snow=C('snow', 6), gnd=[C('snow', 5), C('snow', 6), C('snow', 7)], crest=C('snow', 7), shade=C('ice', 2), flake=[C('snow', 7), C('foam', 1)],
                  cap=C('snow', 7), cap_shade=C('ice', 3), rock=[C('slate', 1), C('slate', 2), C('slate', 3)], key=(-0.45, -0.75, 0.48), amb=0.30, dl=0.02,
                  rim=_rim(0.95, -0.25, 'light_cool')),
    'storm': dict(sky=[(C('slate', 3), 0.40), (C('slate', 4), 0.34), (C('snow', 2), 0.26)], far=C('snow', 2), far2=C('slate', 4), mid=C('slate', 3),
                  mid_snow=C('snow', 3), gnd=[C('snow', 3), C('snow', 4), C('snow', 5)], crest=C('snow', 6), shade=C('snow', 2), flake=[C('snow', 5), C('snow', 7)],
                  key=(-0.40, -0.78, 0.48), amb=0.30, dl=0.0, rim=_rim(0.9, -0.3, None, 1)),
}


def time_for(base, kind):
    """The hour a form's picture is lit at: Gilded golden hour; Dusk the scene at dusk (a night scene stays night, its lights lower)."""
    if kind == 'gilded': return 'gold'
    if kind == 'dusk': return 'night' if base in ('night',) else 'dusk'
    return base


def look(table, base, kind):
    """The look of a form's picture: the table's entry for its hour, marked pale (lifted a step) or low (night, lights lower)."""
    name = time_for(base, kind); t = dict(table[name]); t['name'] = name; t['kind'] = kind
    if kind == 'pale': t['pale'] = True; t['dl'] = t['dl'] + 0.08; t['amb'] = t['amb'] + 0.08
    if kind == 'dusk' and name == base: t['low'] = True; t['dl'] = t['dl'] - 0.06
    return t


EMBER = {
    'lava': dict(sky=[(C('ember', 0), 0.36), (C('ember', 1), 0.30), (C('fire', 0), 0.18), (C('fire', 1), 0.16)], far=C('basalt', 1), far2=C('obsidian', 1), mid=C('basalt', 0),
                 gnd=[C('basalt', 2), C('basalt', 3), C('ash', 3)], crest=C('basalt', 4), shade=C('basalt', 1), smoke=[C('ember', 1), C('cloth_red', 1)],
                 lava=[C('fire', 1), C('fire', 2), C('fire', 3), C('fire', 4)], key=(-0.45, 0.55, 0.70), amb=0.26, dl=0.02, rim=_rim(-0.95, -0.2, 'fire')),
    'night': dict(sky=[(C('obsidian', 0), 0.40), (C('obsidian', 1), 0.34), (C('ember', 0), 0.26)], far=C('obsidian', 1), far2=C('obsidian', 2), mid=C('basalt', 0),
                  gnd=[C('basalt', 1), C('basalt', 2), C('basalt', 3)], crest=C('basalt', 3), shade=C('basalt', 0), smoke=[C('obsidian', 1), C('obsidian', 2)],
                  lava=[C('fire', 1), C('fire', 2), C('fire', 3), C('fire', 4)], star=[C('obsidian', 4), C('ash', 7)], key=(-0.40, 0.45, 0.80), amb=0.22, dl=-0.04,
                  rim=_rim(0.9, -0.3, 'fire')),
    'dusk': dict(sky=[(C('cloth_purple', 1), 0.32), (C('berry', 1), 0.26), (C('cloth_red', 2), 0.22), (C('cloth_orange', 2), 0.20)], far=C('obsidian', 2), far2=C('cloth_purple', 1),
                 mid=C('obsidian', 1), gnd=[C('ash', 3), C('ash', 4), C('ash', 5)], crest=C('ash', 6), shade=C('ash', 2), smoke=[C('cloth_purple', 2), C('berry', 2)],
                 lava=[C('fire', 1), C('fire', 2), C('fire', 3), C('fire', 4)], key=(-0.9, -0.15, 0.4), amb=0.22, dl=-0.06, rim=_rim(-0.9, -0.3, 'cloth_orange')),
    'smoke': dict(sky=[(C('ash', 3), 0.36), (C('ash', 4), 0.30), (C('clay', 1), 0.18), (C('clay', 2), 0.16)], far=C('ash', 2), far2=C('ash', 3), mid=C('ash', 1),
                  gnd=[C('ash', 3), C('ash', 4), C('ash', 5)], crest=C('ash', 6), shade=C('ash', 2), smoke=[C('ash', 4), C('ash', 5)],
                  lava=[C('fire', 1), C('fire', 2), C('fire', 3), C('fire', 4)], key=(-0.3, 0.5, 0.8), amb=0.26, dl=0.0, rim=_rim(0.0, 1.0, 'fire')),
    'gold': dict(sky=[(C('cloth_orange', 3), 0.28), (C('cloth_orange', 4), 0.26), (C('light_warm', 1), 0.24), (C('light_warm', 2), 0.22)], far=C('clay', 2), far2=C('clay', 3),
                 mid=C('clay', 1), gnd=[C('ash', 5), C('ash', 6), C('ash', 7)], crest=C('sand', 5), shade=C('ash', 4), smoke=[C('clay', 3), C('skin_1', 2)],
                 lava=[C('fire', 2), C('fire', 3), C('fire', 4), C('fire', 5)], key=(-0.88, -0.25, 0.42), amb=0.28, dl=0.04, rim=_rim(-1.0, -0.2, 'light_warm')),
}
EMBER['eruption'] = dict(EMBER['lava'], sky=[(C('ember', 0), 0.30), (C('ember', 1), 0.26), (C('fire', 1), 0.24), (C('fire', 2), 0.20)])


GLIM = {
    'night': dict(sky=[(C('ground_crystal', 0), 0.36), (C('ground_crystal', 1), 0.34), (C('ground_crystal', 2), 0.30)], far=C('ground_crystal', 1), far2=C('ground_crystal', 2),
                  mid=C('ground_crystal', 1), gnd=[C('ground_crystal', 2), C('ground_crystal', 3), C('ground_crystal', 4)], crest=C('ground_crystal', 5), shade=C('ground_crystal', 1),
                  star=[C('petal_violet', 4), C('crystal_blue', 4), C('salt', 4)], moon=C('salt', 3), moon_halo=C('ground_crystal', 3), glow='crystal_blue',
                  key=(-0.35, -0.80, 0.50), amb=0.22, dl=-0.08, rim=_rim(0.85, -0.45, 'crystal_blue')),
    'dusk': dict(sky=[(C('adamant', 2), 0.32), (C('adamant', 3), 0.26), (C('crystal_violet', 3), 0.22), (C('cloth_pink', 3), 0.20)], far=C('adamant', 2), far2=C('ground_crystal', 3),
                 mid=C('ground_crystal', 2), gnd=[C('ground_crystal', 4), C('ground_crystal', 5), C('ground_crystal', 6)], crest=C('ground_crystal', 7), shade=C('ground_crystal', 3),
                 star=[C('cloth_pink', 4), C('petal_violet', 4)], moon=C('cloth_pink', 4), moon_halo=C('crystal_violet', 3), glow='crystal_pink',
                 key=(-0.9, -0.15, 0.40), amb=0.24, dl=-0.04, rim=_rim(-0.9, -0.3, 'cloth_orange')),
    'day': dict(sky=[(C('crystal_blue', 2), 0.38), (C('crystal_blue', 3), 0.34), (C('light_cool', 2), 0.28)], far=C('ground_crystal', 4), far2=C('ground_crystal', 5),
                mid=C('ground_crystal', 3), gnd=[C('ground_crystal', 5), C('ground_crystal', 6), C('ground_crystal', 7)], crest=C('petal_violet', 4), shade=C('ground_crystal', 4),
                cloud=[C('snow', 6), C('snow', 7)], glow='crystal_pink', key=(-0.55, -0.70, 0.46), amb=0.26, dl=0.02, rim=_rim(0.9, -0.3, 'light_warm')),
    'cave': dict(sky=[(C('ground_crystal', 0), 0.5), (C('ground_crystal', 1), 0.5)], far=C('ground_crystal', 1), far2=C('ground_crystal', 2), mid=C('ground_crystal', 1),
                 gnd=[C('ground_crystal', 1), C('ground_crystal', 2), C('ground_crystal', 3)], crest=C('ground_crystal', 4), shade=C('ground_crystal', 0), glow='crystal_violet',
                 key=(0.7, -0.5, 0.5), amb=0.22, dl=-0.04, rim=_rim(-0.9, -0.3, 'crystal_violet')),
    'gold': dict(sky=[(C('cloth_blue', 4), 0.26), (C('cloth_pink', 4), 0.26), (C('skin_1', 3), 0.24), (C('light_warm', 2), 0.24)], far=C('petal_violet', 3), far2=C('cloth_pink', 3),
                 mid=C('cloth_purple', 3), gnd=[C('cloth_pink', 3), C('skin_1', 2), C('skin_1', 3)], crest=C('fur_cream', 4), shade=C('petal_violet', 3),
                 moon=C('fur_cream', 4), moon_halo=C('light_warm', 1), star=[C('magic_gold', 4)], glow='magic_gold', cloud=[C('fur_cream', 3), C('fur_cream', 4)],
                 key=(-0.88, -0.25, 0.42), amb=0.28, dl=0.04, rim=_rim(-1.0, -0.2, 'light_warm')),
}


RUIN = {
    'torch': dict(wall=[C('stone_warm', 0), C('stone_warm', 1), C('stone_warm', 2)], floor=[C('stone_warm', 1), C('stone_warm', 2)], dark=C('ink', 1), light='light_warm',
                  key=(-0.8, -0.3, 0.5), amb=0.22, dl=-0.02, rim=_rim(0.9, -0.3, 'light_warm')),
    'shaft': dict(wall=[C('stone', 0), C('stone', 1), C('stone', 2)], floor=[C('stone', 1), C('stone', 2)], dark=C('ink', 1), light='light_cool',
                  key=(0.6, -0.7, 0.4), amb=0.24, dl=-0.04, rim=_rim(0.8, -0.6, 'light_cool')),
    'candle': dict(wall=[C('wood_dark', 0), C('wood_dark', 1), C('wood_dark', 2)], floor=[C('stone_warm', 0), C('stone_warm', 1)], dark=C('ink', 0), light='light_warm',
                   key=(0.2, -0.3, 0.9), amb=0.2, dl=-0.04, rim=_rim(-0.9, -0.3, 'light_warm')),
    'night': dict(sky=[(C('cloth_navy', 0), 0.4), (C('cloth_navy', 1), 0.34), (C('cloth_navy', 2), 0.26)], wall=[C('slate', 0), C('slate', 1), C('slate', 2)],
                  floor=[C('slate', 1), C('slate', 2)], dark=C('ink', 1), light='light_cool', star=[C('snow', 5), C('light_cool', 1)], moon=C('snow', 7),
                  key=(-0.8, -0.4, 0.45), amb=0.22, dl=-0.08, rim=_rim(-0.9, -0.4, 'light_cool')),
    'dusk': dict(wall=[C('ink', 1), C('ink', 2), C('ink', 3)], floor=[C('ink', 2), C('ink', 3)], dark=C('ink', 0), light='light_cool', sky=[(C('cloth_navy', 0), 0.5), (C('cloth_navy', 1), 0.5)],
                 star=[C('cloth_navy', 4)], moon=C('cloth_navy', 4), key=(-0.6, -0.5, 0.5), amb=0.2, dl=-0.1, rim=_rim(0.9, -0.3, 'light_cool')),
    'gold': dict(wall=[C('wood', 1), C('wood', 2), C('stone_warm', 3)], floor=[C('stone_warm', 2), C('stone_warm', 3)], dark=C('wood_dark', 0), light='light_warm',
                 sky=[(C('cloth_orange', 3), 0.3), (C('light_warm', 1), 0.35), (C('light_warm', 2), 0.35)], star=[C('magic_gold', 4)], moon=C('fur_cream', 4),
                 key=(-0.88, -0.25, 0.42), amb=0.28, dl=0.04, rim=_rim(-1.0, -0.2, 'light_warm')),
}


def ruin_look(base, kind):
    """A ruin picture's look: as look(), but the Dusk form of an indoor scene is the same hall with its lights lower and cooler."""
    if kind == 'dusk':
        t = dict(RUIN['dusk']); t['name'] = 'dusk'; t['kind'] = kind; t['low'] = True; t['base'] = base; return t
    t = look(RUIN, base, kind); t['base'] = base; return t
