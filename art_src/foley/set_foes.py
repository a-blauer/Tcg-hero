"""The other side of a fight.
    ready_*   the moment before the blow, which is the player's to act on: whatever it strikes with, made ready. All of them speak at once (within a hundredth of a second) and are over in a
              quarter of one, so that they all say "now", each in its own way.
    foe_*     the blow itself, loudest about seven hundredths of a second in, which is when it lands (Creature.HIT_AT)
    shot_*    what is spat, thrown or cast
    gather_*  a spell being gathered, by its element, and  blast_*  the ground going up when it lands
    v_*       the voices: a grunt of effort as they draw back
Which enemy has which is in src/foe_voice.gd. The voices are a cat asking for its dinner, a didgeridoo, a cello and a thumb rubbed over a drum, played slower or faster, a rattle and a
scraped gourd: nobody was asked to growl into a microphone."""
from kit import *
from reg import snd
from set_shop import cover, knock, tines, sheet
from set_fight import air, flesh, drum, steel, saw, swell, glass, rubble, dust

def tremble(x, hz, deep=0.6, r=None):
    """Shaken, as a bleat is, or rough, as a croak is (hz over 30)."""
    t = np.arange(len(x)) / SR; return x * (1 - deep * (0.5 + 0.5 * np.cos(2 * np.pi * hz * t + 0.6 * np.sin(2 * np.pi * hz * 0.31 * t))))
def bend(x, a, b):
    """The pitch going from a to b half steps over its length."""
    n = len(x); k = 2 ** (np.linspace(a, b, n) / 12.0); p = np.cumsum(k); p = p[p < n - 2]; i = p.astype(int); f = p - i; return x[i] * (1 - f) + x[i + 1] * f
def cat(n, t, d, semis, top=5000): x = lp(hp(pitch(bit('Cat Meows - Food Time %d' % n, t, d * 2 ** (semis / 12.0) + 0.02, 0.008, 0.05), semis), 120), top); return x[:N(d)]
def horn(name, a, d, semis, top=2200): x = lp(pitch(rec(name, a, a + d * 2 ** (semis / 12.0) + 0.05), semis), top); return fade_ends(x[:N(d)], 0.006, 0.08)
def rub(name, t, d, semis, top=1400): return fade_ends(lp(pitch(bit(name, t, d * 2 ** (semis / 12.0) + 0.02, 0.01, 0.05), semis), top)[:N(d)], 0.01, 0.07)
def click(k, semis=0.0, t60=0.035, top=5200): return die(lp(pitch(rec(['Big Cube - Click 1', 'Big Cube - Click 2', 'Small Cube - Drop 2', 'Small Cube - Drop 3'][k % 4]), semis), top), t60)
def twig(semis=0.0, t60=0.05, k=0, top=3800): return die(lp(pitch(rec(['wood_click_f_rr1', 'wood_click2_mp', 'Claves1_Hit_v1_rr1_Mid', 'wood_click_f_rr2'][k % 4]), semis), top), t60)
def goosh(k, d, semis=-4.0, top=2600):
    n, t = [('Uncomfortable Gooshy Sounds 1', 0.05), ('Uncomfortable Gooshy Sounds 3', 0.52), ('Uncomfortable Gooshy Sounds 1', 1.66), ('Uncomfortable Gooshy Sounds 3', 2.70), ('Uncomfortable Gooshy Sounds 1', 2.80), ('Uncomfortable Gooshy Sounds 3', 4.30)][k % 6]
    return fade_ends(lp(pitch(bit(n, t, d * 2 ** (semis / 12.0) + 0.02, 0.003, 0.08), semis), top)[:N(d)], 0.002, 0.08)
def gravel(t, d, semis=0.0, top=1400): return fade_ends(lp(pitch(bit('Chair Roll 2', t, d * 2 ** (semis / 12.0) + 0.02, 0.01, 0.06), semis), top)[:N(d)], 0.01, 0.06)
S4 = [0, 1.6, -1.6, 0.8]; S3 = [0, 1.4, -1.4]
def ready(x): return cut(room(x, wet=0.06), 0.30, 0.12)

# ------------------------------------------------------------------ made ready
@snd('ready_blade', 4, -19.5)
def ready_blade(r, k): return ready(lay((die(hp(lp(pitch(bit(['Small Knife - Unsheath 2', 'Big Knife - Unsheath 2', 'Small Knife - Unsheath 1', 'Big Knife - Unsheath 1'][k], [0.375, 0.235, 0.495, 1.275][k], 0.22, 0.001, 0.08), -2), 7500), 700), 0.17), 0.0, 1.0), (steel(-2 + S4[k], 0.16, k, 6500), 0.0, 0.45)))
@snd('ready_club', 4, -19.5)
def ready_club(r, k):
    """The head of it slapped into the other hand."""
    return ready(lay((die(lp(pitch(rec(['SoloClap_vl3', 'SoloClap_vl2', 'SoloClap_vl4', 'SoloClap_vl3'][k]), -7 + S4[k]), 2400), 0.09), 0.0, 0.8), (die(lp(pitch(rec('Good Thunk'), -4 + S4[k]), 1600), 0.12), 0.0, 1.0), (twig(-9 + S4[k], 0.07, k, 2200), 0.02, 0.4)))
@snd('ready_spear', 4, -19.5)
def ready_spear(r, k):
    """The shaft run back through the hand and stopped."""
    return ready(lay((swell(lp(pitch(bit('Big Knife - Sheath 1', 0.74 + 0.03 * k, 0.16, 0.004, 0.03), -4 + S4[k]), 3600), 0.05, 0.14), 0.0, 0.8), (twig(-5 + S4[k], 0.06, k), 0.10, 1.0), (click(k, 0), 0.0, 0.35)))
@snd('ready_claw', 4, -19.5)
def ready_claw(r, k):
    """Three claws let out, one after the other."""
    return ready(lay(*[(die(hp(lp(pitch(bit('Jagged Scissors %d' % (1 + (i + k) % 2), [0.12, 0.08][(i + k) % 2], 0.05, 0.001, 0.03), S4[k] + i), 7000), 900), 0.05), 0.034 * i, 0.8 + 0.1 * i) for i in range(3)], (click(k, -4), 0.0, 0.5)))
@snd('ready_fang', 4, -19.5)
def ready_fang(r, k):
    """Teeth: they meet twice."""
    return ready(lay((twig(-3 + S4[k], 0.035, k), 0.0, 0.8), (click(k, -5), 0.0, 0.6), (twig(-5 + S4[k], 0.04, k + 1), 0.085, 1.0), (click(k + 1, -6), 0.085, 0.6), (swell(lp(pitch(bit('Plop - Sputter 2', 0.02, 0.24, 0.01, 0.1), -4), 2600), 0.05, 0.2), 0.01, 0.35)))
@snd('ready_sting', 4, -19.5)
def ready_sting(r, k):
    """A dry buzz, higher and higher."""
    x = pitch(bit(['Ratchet2_Fast_rr1_Mid', 'Ratchet1_Fast_rr1_Mid'][k % 2], 0.3 + 0.2 * k, 0.4, 0.002, 0.03), -5 + S4[k]); return ready(lay((swell(bend(lp(x, 5200), 0, 6), 0.10, 0.22, 0.8), 0.0, 1.0), (click(k), 0.0, 0.5)))
@snd('ready_snap', 4, -19.5)
def ready_snap(r, k):
    """Pincers opened and shut."""
    return ready(lay((twig(-7 + S4[k], 0.05, 2, 2800), 0.0, 1.0), (die(lp(bit('Jagged Scissors 2', 0.53, 0.12, 0.001, 0.05), 5200), 0.08), 0.0, 0.5), (twig(-4 + S4[k], 0.04, 2, 3000), 0.07, 0.7)))
@snd('ready_stone', 4, -19.5)
def ready_stone(r, k):
    """A stone arm coming up off its shoulder."""
    return ready(lay((swell(gravel([0.28, 2.16, 2.46, 0.9][k], 0.24, 6, 2200), 0.03, 0.22), 0.0, 1.0), (die(lp(pitch(rec('Claves1_Hit_v1_rr1_Mid'), -15 + S4[k]), 1700), 0.07), 0.0, 0.9), (die(lp(pitch(rec('Cajon_hit1_mp_rr1'), -4), 1100), 0.09), 0.09, 0.5)))
@snd('ready_wood', 4, -19.5)
def ready_wood(r, k):
    """A branch bent back until it creaks."""
    return ready(lay((swell(lp(pitch(bit('Small Cube - Squeeze %d' % (1 + k % 3), [0.0, 0.0, 0.0, 0.84][k], 0.18, 0.002, 0.04), -6 + S4[k]), 3000), 0.12, 0.24, 0.8), 0.0, 1.0), (twig(-8 + S4[k], 0.07, k, 2200), 0.0, 0.8)))
@snd('ready_beak', 4, -19.5)
def ready_beak(r, k):
    """A beak clapped: tk-tk."""
    return ready(lay((twig(1 + S4[k], 0.03, 0), 0.0, 0.9), (twig(-1 + S4[k], 0.035, 1), 0.07, 1.0), (click(k), 0.07, 0.3)))
@snd('ready_ghost', 4, -20.0)
def ready_ghost(r, k):
    """A bowed bar that starts from nothing and bends away, cold."""
    x = bend(note('bowed_vibes', [74, 76, 71, 73][k], 1.2), 0, -3.5); x = x[N(0.12):]; return cut(room(lay((swell(x, 0.02, 0.7, 1.4), 0.0, 1.0), (swell(lp(hp(bit('Air Vent', 4 + 3 * k, 0.6), 300), 2200), 0.03, 0.5), 0.0, 0.4)), wet=0.18, t60=0.5), 0.85, 0.5)
@snd('ready_bow', 4, -19.5)
def ready_bow(r, k):
    """A string drawn to the cheek."""
    return ready(lay((swell(lp(pitch(bit('bassdrum_rub12', 0.6 + 0.3 * k, 0.7, 0.01, 0.03), 14 + S4[k]), 1800), 0.14, 0.24, 0.8), 0.0, 0.7), (die(note('strum', 57 + S4[k], 0.2), 0.08), 0.0, 0.7), (lp(pitch(bit('Small Cube - Squeeze 2', 0.0, 0.14, 0.002, 0.04), -4), 3200), 0.04, 0.4)))
@snd('ready_gulp', 4, -19.5)
def ready_gulp(r, k):
    """A throat filling."""
    return ready(lay((die(lp(pitch(rec('Bottle Pop 2'), -9 + S4[k]), 1500), 0.09), 0.0, 1.0), (goosh(k, 0.22, -3 + S4[k]), 0.01, 0.8), (die(lp(pitch(rec('Bottle Pop 2'), -4 + S4[k]), 1700), 0.06), 0.10, 0.7)))
@snd('ready_rush', 4, -19.5)
def ready_rush(r, k):
    """A hoof drawn back over the ground, twice as heavy as it need be."""
    return ready(lay((drum('HDrumL_HitMuted_v2_rr%d_Sum' % (1 + k % 2), 3 + S4[k], 0.14, 700), 0.0, 1.0), (swell(lp(pitch(rec('HDrumS_Hand_v1_rr1_Sum'), -5 + S4[k]), 2400), 0.03, 0.22), 0.01, 0.7), (dust(-6, 0.18, 2400, k), 0.03, 0.4)))
@snd('ready_magic', 4, -20.0)
def ready_magic(r, k):
    """A bent blade let go: it wobbles on."""
    return cut(room(lay((die(saw(['Flick 03', 'Flick 04', 'Flick 03', 'Flick 01'][k], 0.0, 0.8, [3, 5, 0, 6][k], 4200), 0.55), 0.0, 1.0), (glass([74, 76, 71, 78][k], 0.5, 0.04, k % 2), 0.0, 0.35)), wet=0.12, t60=0.35), 0.72, 0.4)

# ------------------------------------------------------------------ the blow
def blow(swish, land, w=0.55): return cut(lay((swish, 0.0, w), (land, 0.058, 1.0)), 0.30, 0.12)
@snd('foe_slash', 4, -20.5)
def foe_slash(r, k): return blow(air(['Swish 4', 'Slash', 'Swish 5', 'Swish 4'][k], S4[k], 4200), lay((die(lp(pitch(rec('Slap the Melon %d' % (1 + k % 3)), -1 + S4[k]), 3400), 0.07), 0.0, 1.0), (steel(-4 + S4[k], 0.10, k, 5200), 0.0, 0.18)))
@snd('foe_club', 4, -20.5)
def foe_club(r, k): return blow(air('Swish 1', -6 + S4[k], 2200), lay((die(lp(pitch(rec('Good Thunk'), -5 + S4[k]), 1500), 0.14), 0.0, 1.0), (drum('HDrumS_HitMuted_v3_rr%d_Sum' % (1 + k % 2), -4 + S4[k], 0.14, 700), 0.0, 0.9)))
@snd('foe_jab', 4, -20.5)
def foe_jab(r, k): return blow(air('Slash', 2 + S4[k], 5000), lay((die(lp(pitch(rec('Thunk 2'), S4[k]), 2600), 0.06), 0.0, 1.0), (twig(-6 + S4[k], 0.04, k), 0.0, 0.4)))
@snd('foe_rip', 4, -20.5)
def foe_rip(r, k): return blow(air('Swish 5', S4[k], 4200), lay((die(lp(pitch(bit(['Rip and Tear 2', 'Rip and Tear 1', 'Rip and Tear 2', 'Rip and Tear 1'][k], [0.835, 0.0, 0.88, 0.55][k], 0.2, 0.001, 0.08), S4[k]), 4000), 0.16), 0.0, 1.0), (die(lp(pitch(rec('Slap the Melon 2'), -4), 1800), 0.06), 0.0, 0.5)))
@snd('foe_bite', 4, -20.5)
def foe_bite(r, k): return blow(air('Whistle 2', 2, 2600, 0.12), lay((twig(-6 + S4[k], 0.045, k, 2600), 0.0, 1.0), (click(k, -6), 0.0, 0.6), (die(lp(bit('Rip and Tear 2', 0.86, 0.14, 0.001, 0.05), 2600), 0.10), 0.006, 0.45), (die(lp(pitch(rec('Thunk 1'), 2), 1400), 0.06), 0.0, 0.6)), 0.3)
@snd('foe_zip', 4, -20.5)
def foe_zip(r, k):
    x = lp(pitch(bit(['Ratchet2_Fast_rr1_Mid', 'Ratchet1_Fast_rr1_Mid'][k % 2], 0.5 + 0.2 * k, 0.2, 0.004, 0.04), -2 + S4[k]), 5600); return blow(lay((air('Slash', 6 + S4[k], 6000), 0.0, 1.0), (swell(bend(x, 4, -3), 0.06, 0.16), 0.0, 0.6)), die(lp(pitch(rec('Thunk 2'), 4), 3000), 0.04), 0.8)
@snd('foe_pinch', 4, -20.5)
def foe_pinch(r, k): return blow(die(lp(bit('Jagged Scissors 1', 0.54, 0.1, 0.001, 0.04), 5200), 0.09), lay((twig(-8 + S4[k], 0.06, 2, 2400), 0.0, 1.0), (die(lp(pitch(rec('Small Can - Dent 1'), -6 + S4[k]), 3200), 0.05), 0.0, 0.4)), 0.5)
@snd('foe_smash', 4, -20.0)
def foe_smash(r, k): return cut(lay((air('Swish 1', -7, 1800), 0.0, 0.4), (drum('BDrumNew_hit_v3_rr%d_Sum' % (1 + k % 2), 2 + S4[k], 0.18, 600), 0.058, 1.0), (die(lp(pitch(rec('Claves1_Hit_v1_rr1_Mid'), -16 + S4[k]), 1500), 0.07), 0.058, 0.7), (rubble(r, 0.22, 7, 0.02, 2600), 0.07, 0.4)), 0.36, 0.14)
@snd('foe_whump', 4, -20.5)
def foe_whump(r, k): return cut(lay((air('Woom 2', 4 + S4[k], 700, 0.2), 0.0, 0.6), (die(lp(pitch(rec('Big Thump'), 1 + S4[k]), 1000), 0.18), 0.058, 1.0), (die(lp(pitch(rec('Knock the Melon 1'), S4[k]), 800), 0.16), 0.058, 0.8)), 0.34, 0.14)
@snd('foe_peck', 4, -20.5)
def foe_peck(r, k): return blow(air('Slash', 5, 4600), lay((twig(0 + S4[k], 0.035, 1), 0.0, 1.0), (die(lp(rec('Thunk 1'), 1600), 0.05), 0.0, 0.7)), 0.4)
@snd('foe_chill', 3, -21.0)
def foe_chill(r, k):
    """Something cold goes through you."""
    x = bend(note('bowed_vibes', [69, 71, 67][k], 1.0), 2, -4)[N(0.1):]; return cut(room(lay((swell(x, 0.06, 0.7, 1.2), 0.0, 0.9), (swell(lp(hp(bit('Air Vent', 6 + k, 0.7), 400), 2600), 0.06, 0.6), 0.0, 0.7), (air('Swish 1', -4, 2600), 0.0, 0.6)), wet=0.18, t60=0.5), 0.85, 0.45)

# ------------------------------------------------------------------ what is spat, thrown and cast
@snd('shot_spit', 4, -20.5)
def shot_spit(r, k): return cut(lay((die(lp(pitch(rec('Bottle Pop 1'), -3 + S4[k]), 2400), 0.05), 0.0, 1.0), (goosh(k + 1, 0.16, 1 + S4[k], 3600), 0.0, 0.6), (air('Slash', 0, 3600), 0.01, 0.45)), 0.24, 0.1)
@snd('shot_fire', 4, -20.5)
def shot_fire(r, k): return cut(lay((air(['Woom 3', 'Woom 2', 'Woom 4', 'Woom 2'][k], 6 + S4[k], 1300, 0.34), 0.0, 1.0), (swell(lp(bit('Air Vent', 3 + 2 * k, 0.34), 2400), 0.03, 0.32), 0.0, 0.5), (lp(pitch(bit('Big Crackle', [0.42, 0.58, 1.78, 0.9][k], 0.3, 0.002, 0.1), 3), 4200), 0.02, 0.34)), 0.38, 0.16)
@snd('shot_ice', 4, -20.5)
def shot_ice(r, k): return cut(room(lay((die(note('psaltery_pluck', [88, 90, 86, 89][k], 0.4), 0.22), 0.0, 0.55), (die(lp(pitch(rec('Small Can - Flick Tab 2'), 5 + S4[k]), 6000), 0.06), 0.0, 0.7), (lp(pitch(bit('Plaster Clatter', 1.64, 0.2, 0.001, 0.1), 5 + S4[k]), 6500), 0.01, 0.4), (air('Slash', 3, 4600), 0.0, 0.6)), wet=0.10, t60=0.25), 0.42, 0.2)
@snd('shot_puff', 4, -20.5)
def shot_puff(r, k): return cut(lay((swell(lp(pitch(bit('Plop - Airy %d' % [1, 3, 4, 1][k], [0.06, 0.02, 0.02, 0.10][k], 0.3, 0.002, 0.1), -9), 1700), 0.02, 0.26), 0.0, 1.0), (die(lp(pitch(rec('Bottle Pop 2'), -10 + S4[k]), 1100), 0.10), 0.0, 0.8)), 0.30, 0.14)
@snd('shot_rock', 4, -20.5)
def shot_rock(r, k): return cut(lay((air(['Swish 1', 'Classic Swish 3', 'Swish 6', 'Classic Swish 1'][k], -5, 2000), 0.0, 1.0), (die(lp(pitch(rec('Claves1_Hit_v1_rr1_Mid'), -14 + S4[k]), 1700), 0.05), 0.0, 0.5)), 0.32, 0.14)
@snd('shot_spark', 4, -20.5)
def shot_spark(r, k): return cut(lay((die(lp(pitch(rec('SNAP'), -7 + S4[k]), 6000), 0.05), 0.0, 1.0), (die(lp(pitch(rec('Small Can - Pluck Tab 2'), 7 + S4[k]), 5000), 0.09), 0.0, 0.6)), 0.15, 0.07)
@snd('shot_wind', 4, -20.5)
def shot_wind(r, k): return cut(lay((air(['Whistle 1', 'Whistle 4', 'Whistle 5', 'Whistle 6'][k], S4[k], 3200, 0.34), 0.0, 1.0), (air('Gentle Swish', -2, 2400), 0.0, 0.6)), 0.36, 0.16)
@snd('shot_flock', 4, -20.5)
def shot_flock(r, k):
    """Many small wings: the corner of a book let run."""
    x = lp(hp(pitch(bit('Riffle Pages 1', [0.44, 1.74, 3.36, 4.18][k], 0.36, 0.01, 0.12), 2), 150), 4200); return cut(lay((x, 0.0, 1.0), (sheet('Page Turn Fast', [0.12, 1.98, 3.36, 4.68][k], 0.3, 4600, 0.01, 0.1), 0.0, 0.7)), 0.36, 0.16)

# ------------------------------------------------------------------ spells
@snd('gather_fire', 3, -21.5)
def gather_fire(r, k): return cut(lay((swell(lp(bit('Air Vent', 5 + 4 * k, 0.9), 1300), 0.55, 0.7), 0.0, 1.0), (swell(lp(pitch(bit('Big Crackle', 0.42 + 0.7 * k, 0.8), 2), 4200), 0.55, 0.7), 0.0, 0.45), (swell(air('Woom 4', 3, 700, 0.9), 0.5, 0.7), 0.0, 0.6)), 0.72, 0.16)
@snd('gather_ice', 3, -21.5)
def gather_ice(r, k): return cut(room(lay((glass([78, 76, 79][k], 1.0, 0.7), 0.0, 0.8), (glass([79.2, 77.3, 80.1][k], 1.0, 0.8, 1), 0.0, 0.5), (swell(lp(pitch(bit('Small Cube - Squeeze %d' % (1 + k), 0.0, 0.9, 0.05, 0.2), 6), 6000), 0.7, 0.95), 0.0, 0.4)), wet=0.14, t60=0.4), 1.1, 0.35)
@snd('gather_storm', 3, -21.0)
def gather_storm(r, k): return cut(lay((swell(lp(pitch(bit('Fake Thunder 1', [0.08, 2.98, 9.80][k], 1.6), 8), 600), 0.5, 0.7), 0.0, 1.0), (swell(lp(hp(bit('Outdoor AC Unit', 5 + 4 * k, 0.8), 500), 4200), 0.55, 0.7), 0.0, 0.35), (die(lp(pitch(rec('SNAP'), -4), 6000), 0.03), 0.30, 0.25), (die(lp(pitch(rec('SNAP'), -2), 6000), 0.03), 0.47, 0.35)), 0.72, 0.16)
@snd('gather_shadow', 3, -21.5)
def gather_shadow(r, k): return cut(room(lay((swell(lp(pitch(rec('gong_scrape_mf', 0.4 + 0.5 * k, 4.0 + 0.5 * k), -5), 1500), 0.8, 1.2), 0.0, 1.0), (swell(lp(bend(note('cello_long', 38, 1.6), 0, -2), 900), 0.8, 1.2), 0.0, 0.8)), wet=0.16, t60=0.5), 1.3, 0.4)
@snd('gather_green', 3, -21.5)
def gather_green(r, k): return cut(lay((swell(lp(sheet('Paper Scraps', [0.08, 1.42, 2.24][k], 0.7, 4200), 3600), 0.5, 0.66), 0.0, 0.8), (swell(lp(pitch(bit('Small Cube - Squeeze %d' % (1 + k), 0.0, 0.5, 0.05, 0.1), -8), 2200), 0.5, 0.68), 0.0, 0.8), (twig(-7, 0.05, k, 2200), 0.24, 0.4), (twig(-5, 0.05, k + 1, 2200), 0.42, 0.5)), 0.70, 0.14)
@snd('gather_water', 3, -21.5)
def gather_water(r, k): return cut(lay((swell(svf(bit('Sink and Faucet', 14 + 9 * k, 0.75), np.linspace(260, 900, N(0.75)), 3.0), 0.55, 0.72), 0.0, 1.0), (swell(goosh(k, 0.6, -4), 0.4, 0.6), 0.05, 0.5)), 0.74, 0.16)
@snd('gather_crystal', 3, -21.5)
def gather_crystal(r, k): return cut(room(lay((swell(lp(note('psaltery', [83, 81, 84][k], 1.2), 5000), 0.8, 1.1), 0.0, 0.7), (swell(note('bowed_vibes', [76, 74, 77][k], 1.2), 0.8, 1.1), 0.0, 0.9)), wet=0.16, t60=0.5), 1.25, 0.4)
@snd('gather_earth', 3, -21.0)
def gather_earth(r, k): return cut(lay((swell(gravel([0.28, 2.16, 0.9][k], 0.75, -2, 1100), 0.55, 0.72), 0.0, 1.0), (swell(lp(pitch(rec('OceanDrum_Sus_1_Mid', 5 + 3 * k, 8 + 3 * k, False), -14), 900), 0.55, 0.72), 0.0, 0.7), (rubble(r, 0.6, 9, 0.05, 2000), 0.0, 0.3)), 0.74, 0.16)
@snd('blast_ice', 3, -15.0)
def blast_ice(r, k): return cut(room(lay((lp(pitch(rec('Plaster Clatter 2', [0.16, 1.70, 2.42][k], [0.7, 2.2, 3.0][k]), 2), 6000), 0.0, 0.8), (die(lp(pitch(rec('Small Can - Dent 2'), -2 + S3[k]), 5000), 0.09), 0.0, 0.7), (drum('HDrumL_HitMuted_v3_rr1_Sum', S3[k], 0.2, 700), 0.0, 0.9), (die(note('psaltery_pluck', 85 + S3[k], 0.6), 0.4), 0.0, 0.3), (die(note('psaltery_pluck', 86.4 + S3[k], 0.6), 0.4), 0.012, 0.25)), wet=0.13, t60=0.4), 0.75, 0.35)
@snd('blast_storm', 3, -15.0)
def blast_storm(r, k): return cut(room(lay((die(lp(pitch(rec('SNAP'), -10 + S3[k]), 5200), 0.10), 0.0, 1.0), (drum('BDrumNew_hit_v7_rr%d_Sum' % (1 + k % 2), 2 + S3[k], 0.3, 900), 0.0, 1.0), (die(lp(bit('Rip and Tear 2', 0.83, 0.4, 0.001, 0.2), 4200), 0.25), 0.0, 0.5), (lp(pitch(bit('Fake Thunder 1', [2.98, 0.08, 9.80][k], 1.4, 0.004, 0.5), 7), 400), 0.02, 0.8)), size=0.02, wet=0.13, t60=0.4), 0.85, 0.4)
@snd('blast_shadow', 3, -15.0)
def blast_shadow(r, k): return cut(room(lay((soft(die(lp(pitch(rec(['gong_mf', 'gong_f', 'gong_2_mp'][k]), -4), 900), 1.0, 0.1), 3), 0.0, 1.0), (drum('BDrumNew_hit_v5_rr%d_Sum' % (1 + k % 2), -2, 0.35, 500), 0.0, 1.0), (swell(lp(bend(note('cello', 38, 1.0), 0, -4), 1100), 0.04, 0.8), 0.0, 0.5)), wet=0.16, t60=0.6), 1.15, 0.6)
@snd('blast_green', 3, -15.0)
def blast_green(r, k): return cut(lay((die(lp(pitch(rec('Rip and Tear 1', [0.0, 0.55, 0.73][k], [0.35, 0.95, 1.1][k]), -2), 3200), 0.24), 0.0, 1.0), (twig(-9 + S3[k], 0.08, k, 2000), 0.0, 0.8), (drum('HDrumL_HitMuted_v2_rr1_Sum', S3[k], 0.18, 600), 0.0, 0.8), (sheet('Paper Scraps', [0.08, 1.42, 2.24][k], 0.35, 4000, 0.01, 0.16), 0.04, 0.35)), 0.46, 0.2)
@snd('blast_water', 3, -15.0)
def blast_water(r, k): return cut(room(lay((die(lp(pitch(rec('Slap the Melon %d' % (1 + k)), -6), 2200), 0.12), 0.0, 1.0), (drum('HDrumL_HitMuted_v3_rr2_Sum', -1 + S3[k], 0.2, 600), 0.0, 0.8), (swell(lp(hp(bit('Sink and Faucet', 24 + 6 * k, 0.6), 250), 3600), 0.04, 0.5), 0.01, 0.6), (goosh(k + 2, 0.4, -2), 0.05, 0.5), (rubble(r, 0.4, 6, 0.12, 1800, -9, -2), 0.0, 0.14)), wet=0.09), 0.66, 0.3)
@snd('blast_crystal', 3, -15.0)
def blast_crystal(r, k): return cut(room(lay((lp(pitch(rec('Small Crushed Can - Clatter', 0.08), 4 + S3[k]), 6000), 0.0, 0.7), (drum('HDrumL_HitMuted_v3_rr1_Sum', 1 + S3[k], 0.18, 700), 0.0, 0.9), *[(die(note('psaltery_pluck', m + S3[k], 0.7), 0.5), 0.009 * i, 0.42) for i, m in enumerate([81, 82.3, 87.1, 88.4])]), wet=0.15, t60=0.5), 0.85, 0.42)
@snd('blast_earth', 3, -15.0)
def blast_earth(r, k): return cut(lay((drum('BDrumNew_hit_v5_rr%d_Sum' % (1 + k % 2), S3[k], 0.28, 600), 0.0, 1.0), (die(lp(pitch(rec('Claves1_Hit_v1_rr1_Mid'), -17 + S3[k]), 1400), 0.09), 0.0, 0.7), (rubble(r, 0.4, 14, 0.03, 2400), 0.0, 0.5), (dust(-8, 0.4, 2000, k), 0.02, 0.4)), 0.56, 0.24)

# ------------------------------------------------------------------ voices
def say(x, d, top=4600, wet=0.06): return cut(room(lp(hp(x, 90), top), wet=wet), d, min(0.16, d * 0.4))
@snd('v_goblin', 4, -19.5)
def v_goblin(r, k): return say(tremble(bend(cat([11, 12, 16, 11][k], [0.08, 0.16, 0.24, 0.20][k], 0.24, -6 + S4[k]), 2, -3), 46, 0.45), 0.26, 3600)
@snd('v_satyr', 4, -19.5)
def v_satyr(r, k): return say(tremble(cat([2, 10, 13, 5][k], [0.10, 0.12, 0.2, 0.15][k], 0.36, -7 + S4[k]), 12.5, 0.75), 0.38, 3400)
@snd('v_jackal', 4, -19.5)
def v_jackal(r, k): a = cat([7, 4, 8, 6][k], [0.06, 0.10, 0.28, 0.30][k], 0.10, 1 + S4[k]); return say(lay((bend(a, -3, 3), 0.0, 0.8), (bend(cat([7, 4, 8, 6][k], [0.20, 0.24, 0.40, 0.42][k], 0.13, 2 + S4[k]), 1, -4), 0.12, 1.0)), 0.28, 4600)
@snd('v_troll', 4, -18.5)
def v_troll(r, k): return say(lay((bend(horn('Didgeridoo1_Bark1_Main_rr3', 0.0, 0.42, -3 + S4[k], 1300), 1, -4), 0.0, 1.0), (rub('bassdrum_rub7', 0.1 + 0.3 * k, 0.4, 5, 900), 0.0, 0.7), (tremble(cat([14, 17, 14, 17][k], 0.3 + 0.2 * k, 0.36, -17), 38, 0.5), 0.02, 0.4)), 0.44, 1900)
@snd('v_walrus', 4, -18.5)
def v_walrus(r, k): return say(lay((bend(horn('Didgeridoo1_BarkDown2_Main', 0.0, 0.42, 1 + S4[k], 1500), 2, -3), 0.0, 1.0), (tremble(lp(pitch(bit('Plop - Sputter 3', [0.0, 1.30, 1.54, 1.84][k], 0.3, 0.004, 0.1), -10), 1200), 24, 0.5), 0.02, 0.6)), 0.42, 2000)
@snd('v_lizard', 4, -19.5)
def v_lizard(r, k): return say(lay((swell(lp(hp(bit('Air Vent', 7 + 3 * k, 0.3), 900), 6000), 0.04, 0.26), 0.0, 0.9), (die(lp(pitch(rec('guiro_short%s' % ['', '2', '3', '4'][k]), 3), 4600), 0.14), 0.0, 0.6)), 0.28, 5600)
@snd('v_toad', 4, -19.0)
def v_toad(r, k):
    """A gourd scraped slowly, far down: that is a toad."""
    return say(lay((lp(pitch(rec(['guiro_long', 'guiro_long2', 'gurio_long4', 'guiro_long'][k], 0, 0.8), -9 + S4[k]), 1700), 0.0, 1.0), (die(lp(pitch(rec('Bottle Pop 2'), -12), 900), 0.14), 0.0, 0.6)), 0.36, 1900)
@snd('v_imp', 4, -19.5)
def v_imp(r, k): return say(lay((bend(cat([9, 1, 3, 15][k], [0.20, 0.20, 0.26, 0.62][k], 0.09, 5 + S4[k]), 0, 5), 0.0, 0.8), (bend(cat([9, 1, 3, 15][k], [0.30, 0.34, 0.40, 0.78][k], 0.10, 6 + S4[k]), 3, -2), 0.09, 1.0), (bend(cat([9, 1, 3, 15][k], [0.40, 0.44, 0.50, 0.9][k], 0.09, 4 + S4[k]), 2, -5), 0.20, 0.7)), 0.30, 5200)
@snd('v_bull', 4, -18.5)
def v_bull(r, k): return say(lay((rub('bassdrum_rub10', [0.3, 1.0, 1.8, 2.6][k], 0.46, 1 + S4[k], 1100), 0.0, 1.0), (bend(horn('Didgeridoo1_Bark1_Main_rr3', 0.0, 0.44, -6 + S4[k], 900), 0, -3), 0.0, 0.9), (swell(lp(bit('Air Vent', 9 + k, 0.3), 1400), 0.05, 0.3), 0.12, 0.3)), 0.48, 1500)
@snd('v_ghoul', 4, -19.0)
def v_ghoul(r, k): return say(lay((tremble(bend(cat([14, 15, 17, 14][k], [0.4, 0.9, 0.6, 0.9][k], 0.44, -13 + S4[k]), 2, -5), 21, 0.5), 0.0, 1.0), (bend(lp(note('cello', 43 + S4[k], 0.5), 1200), 0, -5)[:N(0.42)], 0.0, 0.6)), 0.44, 2200)
@snd('v_dwarf', 4, -19.0)
def v_dwarf(r, k): return say(lay((bend(horn('Didgeridoo1_Short1_Main_rr2', 0.0, 0.26, 3 + S4[k], 1900), 3, -4), 0.0, 1.0), (tremble(cat([2, 11, 2, 11][k], [0.10, 0.10, 0.3, 0.24][k], 0.22, -12 + S4[k]), 34, 0.4), 0.0, 0.6)), 0.28, 2600)
@snd('v_fin', 4, -19.5)
def v_fin(r, k): return say(lay((bend(lp(note('recorder', 60 + S4[k], 0.3), 2000), 3, -6), 0.0, 0.8), (goosh(k, 0.3, 2, 3000), 0.0, 0.7), (die(lp(pitch(rec('Bottle Pop 2'), -6), 1500), 0.08), 0.0, 0.6)), 0.34, 3000)
@snd('v_straw', 4, -19.5)
def v_straw(r, k):
    """Straw has no voice: it rustles, and the pole creaks."""
    return say(lay((sheet('Paper Scraps', [0.08, 1.42, 2.24, 2.46][k], 0.3, 5200, 0.008, 0.12), 0.0, 1.0), (lp(pitch(bit('Small Cube - Squeeze %d' % (1 + k % 3), 0.0, 0.26, 0.004, 0.08), -9), 2200), 0.03, 0.8)), 0.36, 5000)
@snd('v_crow', 4, -19.5)
def v_crow(r, k): x = cat([12, 16, 6, 12][k], [0.20, 0.26, 0.34, 0.34][k], 0.22, -2 + S4[k]); return say(lay((tremble(bend(x, 1, -2), 88, 0.85), 0.0, 1.0), (die(lp(pitch(rec('guiro_short4'), 5), 5000), 0.12), 0.0, 0.35)), 0.26, 4200)
@snd('v_shroom', 4, -19.5)
def v_shroom(r, k): return say(lay((bend(lp(note('recorder', 55 + S4[k], 0.4), 1500), -4, 3), 0.0, 0.9), (swell(lp(pitch(bit('Plop - Airy 1', 0.06, 0.3), -8), 1600), 0.03, 0.26), 0.0, 0.5)), 0.36, 2000)
@snd('v_centaur', 4, -18.5)
def v_centaur(r, k): return say(lay((bend(lp(note('cello', 48 + S4[k], 0.5), 1700), 1, -3)[:N(0.40)], 0.0, 0.9), (bend(horn('Didgeridoo1_Bark1_Main_rr3', 0.0, 0.40, 1 + S4[k], 1500), 1, -2), 0.0, 0.8)), 0.42, 2200)
@snd('v_bones', 4, -19.5)
def v_bones(r, k):
    """Bones: a dry rattle, no two of them the same length."""
    return cut(room(lay(*[(twig(r.uniform(-9, 0), 0.05, int(r.integers(4)), 2800), 0.028 * i + r.uniform(0, 0.012), 1.0 - 0.07 * i) for i in range(9)], (die(lp(pitch(rec('vibraslap_rr%d' % (1 + k)), -10), 2200), 0.25), 0.0, 0.35)), wet=0.08), 0.36, 0.14)
@snd('v_bug', 4, -20.0)
def v_bug(r, k): x = lp(pitch(bit(['Ratchet1_Fast_rr1_Mid', 'Ratchet2_Fast_rr1_Mid'][k % 2], 0.4 + 0.3 * k, 0.3, 0.004, 0.05), -7 + S4[k]), 4200); return say(lay((tremble(bend(x, 0, 3)[:N(0.24)], 17, 0.7), 0.0, 1.0), (die(lp(rec('Cabasa1_Hit_rr%d_Mid' % (1 + k % 2)), 6000), 0.08), 0.0, 0.3)), 0.26, 4600)
@snd('v_ghost', 4, -20.0)
def v_ghost(r, k): x = bend(note('psaltery', [74, 71, 76, 72][k], 1.5), 1, -4); return cut(room(lay((swell(lp(tremble(x, 5.5, 0.35), 1800), 0.18, 1.0), 0.0, 1.0), (swell(lp(hp(bit('Air Vent', 12 + 3 * k, 1.0), 250), 1400), 0.2, 0.95), 0.0, 0.5)), wet=0.22, t60=0.6), 1.1, 0.55)

@snd('horn', 2, -15.0)
def horn_(r, k):
    """A captain calls for help: a long pipe blown hard, twice, and it carries."""
    a = bend(horn('Didgeridoo1_Sus3_Main', 0.5, 0.40, 9 + k, 2600), -2, 0); b = bend(horn('Didgeridoo1_Sus2_Main', 0.4, 1.0, 9 + k, 2600), -3, 0); c = lp(note('cello', 57 + k, 1.1), 2200)
    return cut(room(lay((swell(a, 0.05, 0.34, 0.8), 0.0, 0.8), (swell(b, 0.10, 0.92, 0.8), 0.36, 1.0), (swell(c, 0.08, 0.9, 0.9), 0.37, 0.5)), size=0.04, wet=0.26, t60=0.8, dark=1600), 1.75, 0.6)
