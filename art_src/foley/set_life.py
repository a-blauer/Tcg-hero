"""The world: feet, axes and picks, leaves, and the small creatures. A step is heard more than anything else in the game, so each is hardly more than the give of the ground:
no click at the front, nothing sharp on top, six takes of each."""
from kit import *
from reg import snd
from set_shop import cover, knock, tines, sheet
from set_fight import air, flesh, drum, steel, saw, swell, glass, rubble, dust
from set_foes import bend, tremble, cat, horn, rub, click, twig, goosh, gravel

S6 = [0, 1.3, -1.2, 0.6, -0.6, 2.0]
SKIN = ['HDrumL_HitMuted_v2_rr1_Sum', 'HDrumL_HitMuted_v2_rr2_Sum', 'HDrumS_HitMuted_v2_rr1_Sum', 'HDrumS_HitMuted_v2_rr2_Sum']
def tread(r, k, semis=0.0, t60=0.10, top=700, slow=6.0): return soft(die(lp(pitch(rec(SKIN[k % 4]), semis + S6[k] + (0 if k % 4 < 2 else -5)), top), t60, 0.006), slow)
def grit(r, k, semis, top, t60, slow=10.0): return soft(die(lp(pitch(rec(['LShaker_Shake1D_rr2_Mid', 'LShaker_Shake1U_rr1_Mid', 'LShaker_Shake1D_rr3_Mid', 'LShaker_Hit_rr1_Mid', 'LShaker_Shake1U_rr4_Mid', 'LShaker_Hit_rr2_Mid'][k % 6]), semis + S6[k]), top), t60, 0.01), slow)

# ------------------------------------------------------------------ feet
@snd('step', 6, -28.0)
def step(r, k):
    """Packed earth: the heel, and the ball of the foot rolling after it."""
    return cut(lay((tread(r, k, 1), 0.0, 1.0), (tread(r, k + 1 if k < 5 else 0, 4, 0.07, 900), 0.055, 0.35), (grit(r, k, -7, 2300, 0.10), 0.012, 0.16)), 0.18, 0.08)
@snd('step_grass', 6, -28.5)
def step_grass(r, k):
    """Turf: it gives, and the blades bend over."""
    b = soft(lp(hp(pitch(bit('Paper Flutter 3', [0.0, 0.08, 0.16, 0.60, 0.68, 0.76][k], 0.16, 0.02, 0.08), -4), 300), 2600), 14); return cut(lay((tread(r, k, 0, 0.09, 420, 9.0), 0.0, 1.0), (b, 0.006, 0.30)), 0.19, 0.09)
@snd('step_stone', 6, -28.0)
def step_stone(r, k):
    """Flagstones: a leather heel, short and dry."""
    return cut(room(lay((cover(k, 1 + S6[k], 0.06, 1500), 0.0, 1.0), (soft(twig(-14 + S6[k], 0.035, 2, 1700), 2), 0.0, 0.30), (grit(r, k, -3, 3000, 0.06, 5), 0.035, 0.10)), wet=0.08), 0.17, 0.07)
@snd('step_wood', 6, -28.0)
def step_wood(r, k):
    """Floorboards: hollow under the heel, lighter under the toe."""
    a = soft(die(lp(pitch(rec(['Cajon_hit1_mp_rr1', 'Cajon_hit1_mp_rr2', 'Cajon_hit2_mp_rr1', 'Cajon_hit3_mp_rr1', 'Cajon_hit1_mp_rr2', 'Cajon_hit1_mp_rr1'][k]), 1 + S6[k]), 950), 0.10), 3); b = soft(die(lp(pitch(rec('Cajon_hit1_mp_rr1'), 5 + S6[k]), 1300), 0.06), 3); return cut(room(lay((a, 0.0, 1.0), (b, 0.062, 0.34), (cover(k, 0, 0.05, 1000), 0.0, 0.5)), wet=0.07), 0.20, 0.08)
@snd('step_sand', 6, -28.5)
def step_sand(r, k):
    """Loose sand: only the grains, giving way and sliding back."""
    return cut(lay((grit(r, k, -5, 2600, 0.14, 22), 0.0, 1.0), (tread(r, k, -3, 0.08, 300, 12), 0.0, 0.7), (grit(r, k + 1 if k < 5 else 0, -8, 1900, 0.12, 25), 0.06, 0.4)), 0.22, 0.1)
@snd('step_snow', 6, -28.0)
def step_snow(r, k):
    """Dry snow: it packs under the boot, creaking."""
    c = lp(hp(pitch(bit('Caress the Melon', [0.30, 0.42, 0.54, 1.56, 1.68, 1.80][k], 0.3, 0.02, 0.1), -10), 200), 2600)[:N(0.16)]; return cut(lay((swell(c, 0.05, 0.15, 1.0), 0.0, 1.0), (tread(r, k, -1, 0.08, 420, 10), 0.01, 0.7), (grit(r, k, -9, 1900, 0.10, 16), 0.0, 0.4)), 0.20, 0.09)
@snd('step_wet', 6, -28.0)
def step_wet(r, k):
    """Bog: the foot goes in, and comes out again."""
    return cut(lay((tread(r, k, 0, 0.09, 600, 5), 0.0, 1.0), (goosh(k, 0.16, -3 + S6[k], 2000), 0.004, 0.42), (soft(die(lp(pitch(rec('Bottle Pop 2'), -9 + S6[k]), 1200), 0.05), 3), 0.10, 0.24)), 0.22, 0.09)

# ------------------------------------------------------------------ gathering
@snd('chop', 6, -24.5)
def chop(r, k):
    """An axe set into a trunk: a big warm block of wood, struck with something soft."""
    a = soft(die(lp(pitch(rec(['LogDrumHi_MedM_v1_rr1_Sum', 'LogDrumLo_MedM_v2_rr1_Sum', 'LogDrumHi_MedM_v1_rr1_Sum'][k % 3]), [4, 5, 2, 5, 3, 6][k]), 900), 0.14), 1.5); b = soft(die(lp(pitch(rec(['Cajon_hit1_mp_rr1', 'Cajon_hit1_mp_rr2'][k % 2]), S6[k]), 1700), 0.10), 1.5); c = lp(pitch(bit('Rip and Tear 2', 0.83 + 0.02 * k, 0.12, 0.002, 0.05), -4), 1900)
    return cut(room(lay((a, 0.0, 0.9), (b, 0.0, 0.9), (cover(k, -1, 0.08, 1100), 0.0, 0.5), (die(c, 0.08), 0.008, 0.16)), wet=0.05), 0.20, 0.09)
@snd('mine', 6, -25.5)
def mine(r, k):
    """A pick on a rock out of doors: a round knock, with the least ring of iron in it."""
    s = [0.0, 1.6, -1.4, 0.8, 2.4, -0.7][k]; tock = die(lp(pitch(rec(['Claves1_Hit_v1_rr1_Mid', 'Claves1_Hit_v2_rr1_Mid'][k % 2]), -12.0 + s), 2300), 0.06); iron = die(lp(pitch(rec('BrakeDrum1_YarnM_v%d_rr1_Mid' % (1 + k % 3)), -7 + s), 2000), 0.09)
    return cut(room(lay((soft(tock, 1.4), 0.0, 1.0), (soft(die(lp(pitch(rec('Cajon_hit1_mp_rr2'), s), 1500), 0.08), 1.5), 0.0, 0.8), (soft(iron, 1.5), 0.0, 0.26), (grit(r, k, -4, 2800, 0.07, 4), 0.014, 0.12)), wet=0.07), 0.18, 0.08)
@snd('tool_swing', 5, -28.5)
def tool_swing(r, k):
    """The axe or the pick going through the air: hardly there."""
    return cut(soft(air(['Classic Swish 1', 'Classic Swish 3', 'Gentle Swish', 'Swish 1', 'Classic Swish 2'][k], -7 + [0, 1, 0, -1, -2][k], 1300, 0.2), 20), 0.20, 0.1)
@snd('chop_board', 4, -17.0)
def chop_board(r, k):
    """An axe through a board: the blow, and the fibers going."""
    s = S6[k]; return cut(room(lay((die(lp(pitch(rec('Cajon_hit1_f_rr%d' % (1 + k % 2)), -1 + s), 2200), 0.12), 0.0, 1.0), (die(lp(pitch(rec('LogDrumHi_MedM_v2_rr1_Sum'), 4 + s), 1100), 0.14), 0.0, 0.7), (die(lp(pitch(bit('Rip and Tear 2', 0.83 + 0.03 * k, 0.2, 0.001, 0.08), -2), 3200), 0.13), 0.006, 0.4), (twig(-8 + s, 0.05, k, 2400), 0.03, 0.3)), wet=0.07), 0.26, 0.11)
@snd('rock_hit', 4, -17.0)
def rock_hit(r, k):
    """Something hard on rock, and the chips."""
    s = S6[k]; return cut(room(lay((die(lp(pitch(rec('Claves1_Hit_v2_rr1_Mid'), -11 + s), 2800), 0.07), 0.0, 1.0), (die(lp(pitch(rec('Cajon_hit1_f_rr1'), -2 + s), 1800), 0.09), 0.0, 0.8), (die(lp(pitch(rec('BrakeDrum1_Hammer_v1_rr1_Mid'), -6 + s), 3200), 0.06), 0.0, 0.22), (rubble(r, 0.2, 7, 0.03, 3000), 0.0, 0.3)), wet=0.08), 0.30, 0.12)
@snd('rustle', 5, -25.0)
def rustle(r, k):
    """A bush brushed through."""
    a = lp(hp(pitch(bit(['Paper Scraps', 'Paper Flutter 3', 'Paper Scraps', 'Paper Flutter', 'Paper Scraps'][k], [0.08, 0.0, 1.42, 0.04, 2.24][k], 0.42, 0.03, 0.18), -3), 260), 4000); b = grit(r, k, -2, 3600, 0.2, 30); return cut(lay((a, 0.0, 1.0), (b, 0.04, 0.35), (twig(-3 + S6[k], 0.03, k, 2600), 0.10, 0.14)), 0.38, 0.16)

# ------------------------------------------------------------------ creatures
@snd('cry_growl', 4, -19.0)
def cry_growl(r, k): return cut(room(lay((rub('bassdrum_rub10', [0.3, 1.0, 1.8, 2.6][k], 0.52, 4 + S6[k], 1100), 0.0, 1.0), (tremble(bend(cat([14, 17, 15, 14][k], [0.4, 0.5, 0.9, 0.9][k], 0.5, -15 + S6[k], 1800), 0, -3), 29, 0.6), 0.02, 0.8)), wet=0.06), 0.56, 0.2)
@snd('cry_chirp', 5, -21.0)
def cry_chirp(r, k):
    """A small bird: a clay ocarina played far too fast."""
    a = [88, 91, 86, 93, 89][k]; L = []; t = 0.0
    for i in range([2, 3, 2, 3, 2][k]): L.append((bend(lp(note('ocarina', a + [0, 2, -1][i] + r.uniform(-0.4, 0.4), 0.09), 7000), -2 + r.uniform(-1, 1), 4 + r.uniform(-1, 2))[:N(0.055)], t, [0.8, 1.0, 0.7][i])); t += r.uniform(0.055, 0.075)
    return cut(room(lay(*[(fade_ends(x, 0.004, 0.02), t, g) for x, t, g in L]), wet=0.10), 0.26, 0.08)
@snd('cry_hiss', 4, -21.0)
def cry_hiss(r, k): return cut(lay((swell(tremble(lp(hp(bit('Air Vent', 6 + 4 * k, 0.5), 1200), 7500), 27, 0.45), 0.07, 0.42), 0.0, 1.0), (die(lp(rec('Cabasa1_Rub_v%d_rr1_Mid' % (1 + k % 2)), 7000), 0.2), 0.0, 0.35)), 0.46, 0.18)
@snd('cry_bloop', 4, -19.0)
def cry_bloop(r, k): return cut(room(lay((bend(lp(note('recorder', 52 + S6[k], 0.5), 900), 0, 7)[:N(0.3)], 0.0, 0.8), (goosh(k, 0.4, -6 + S6[k], 1800), 0.0, 0.9), (die(lp(pitch(rec('Bottle Pop 2'), -8 + S6[k]), 1200), 0.09), 0.26, 0.7)), wet=0.07), 0.46, 0.16)
@snd('cry_rumble', 3, -18.0)
def cry_rumble(r, k): return cut(room(lay((gravel([0.28, 2.16, 0.9][k], 0.95, -7, 900), 0.0, 1.0), (bend(horn('Didgeridoo1_Sus%d_Main' % [2, 3, 8][k], 0.4, 0.95, -5, 800), 0, -2), 0.0, 0.9), (die(lp(pitch(rec('Claves1_Hit_v1_rr1_Mid'), -17), 1300), 0.09), 0.12, 0.4), (die(lp(pitch(rec('Claves1_Hit_v2_rr1_Mid'), -19), 1300), 0.09), 0.44, 0.35)), wet=0.08), 1.0, 0.35)
@snd('cry_squeak', 4, -21.0)
def cry_squeak(r, k): return cut(room(lay((bend(cat([9, 1, 3, 10][k], [0.24, 0.30, 0.34, 0.12][k], 0.12, 9 + S6[k], 7000), -2, 4), 0.0, 1.0), (bend(cat([9, 1, 3, 10][k], [0.42, 0.52, 0.56, 0.32][k], 0.11, 10 + S6[k], 7000), 3, -3), 0.13, 0.8)), wet=0.07), 0.28, 0.1)
@snd('c_hurt', 5, -20.0)
def c_hurt(r, k):
    """A creature struck: a soft slap on its hide."""
    return cut(lay((flesh(r, k, -4 + S6[k], 0.08), 0.0, 0.8), (die(lp(pitch(rec('Knock the Melon %d' % (1 + k % 3)), 5 + S6[k]), 900), 0.09), 0.0, 1.0)), 0.16, 0.07)
@snd('c_die', 3, -17.0)
def c_die(r, k):
    """It falls, and lies there."""
    s = [0, -2, 1.5][k]; return cut(lay((die(lp(pitch(rec('Big Thump'), 2 + s), 900), 0.2), 0.0, 1.0), (drum('HDrumL_HitMuted_v3_rr%d_Sum' % (1 + k % 2), -2 + s, 0.2, 500), 0.0, 0.8), (die(lp(pitch(rec('Good Thunk'), -7 + s), 900), 0.12), 0.13, 0.4), (swell(lp(pitch(bit('Plop - Airy 1', 0.06, 0.5), -10), 1300), 0.05, 0.4), 0.05, 0.35), (grit(r, k, -8, 1900, 0.25, 30), 0.03, 0.2)), 0.50, 0.24)
@snd('hatch', 2, -18.0)
def hatch(r, k):
    """An egg giving way: a crack, another, and it opens."""
    def shell(n, s): return die(lp(pitch(rec(['Small Can - Dent 1', 'Big Cube - Click 1', 'Small Crushed Can - Flick Tab 2'][n % 3]), s), 5200), 0.045)
    return cut(room(lay((shell(0, -2), 0.0, 0.7), (shell(1, -5), 0.012, 0.5), (shell(0, 1), 0.24, 0.8), (shell(2, -4), 0.255, 0.6), (lp(pitch(bit('Rip and Tear 2', 0.84, 0.2, 0.002, 0.08), 3), 4600), 0.46, 0.6), (shell(1, -3), 0.46, 0.8), (shell(2, 0), 0.50, 0.6), (bend(cat([9, 3][k], [0.30, 0.34][k], 0.14, 10, 7000), -3, 3), 0.62, 0.55)), wet=0.08), 0.86, 0.16)
