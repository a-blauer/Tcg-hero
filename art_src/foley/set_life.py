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
_spots = {}
def spots(name, lo=500, many=90):
    """Where in a recording something cracks or gives way: its sharpest moments, the strongest first."""
    if name not in _spots:
        x = hp(raw(name), lo); e = np.convolve(np.square(x), np.ones(N(0.0015)) / N(0.0015), 'same'); top = e.max(); gap = N(0.004); L = []
        while len(L) < many:
            i = int(e.argmax())
            if e[i] <= top * 2e-3: break
            L.append(i); e[max(0, i - gap): i + gap] = 0
        _spots[name] = L
    return _spots[name]
def crumbs(r, names, when, lo=400, hi=7000, semis=(-5, 3), ms=(3, 11), uneven=0.8):
    """Ground giving way: dozens of tiny cracks, each cut out of a real one. when: [(from, how long, how many, how strong), ...]: most of them at once, the rest trailing off.
    1.29.1: a step used to be a muted drum with a little sand over it, all of it filtered dark, and the player heard that: "the sound for footsteps sounds pretty muffled"."""
    n = N(max(t + d * 4 for t, d, _, _ in when) + 0.04); o = np.zeros(n)
    for t0, d, m, g in when:
        for q in range(m):
            nm = pick(r, names); L = spots(nm); i = L[int(len(L) * r.random() ** 1.4)]; w = N(r.uniform(*ms) / 1000.0); s = pitch(raw(nm)[max(0, i - N(0.0007)): i + 3 * w], r.uniform(*semis))[:2 * w]; USED[nm] = max(USED.get(nm, 0.0), i / SR + 0.1)
            if len(s) < 40: continue
            s = s * np.exp(-np.arange(len(s)) / (w * 0.42)); s = fade_ends(s / (rms(s) + 1e-9), 0.0003, 0.001); t = N(t0 + min(d * 3.4, d * 0.5 * r.gamma(1.5))); e = min(n, t + len(s)); o[t:e] += s[:e - t] * g * float(np.exp(r.normal(0, uneven))) * np.exp(-max(0.0, t / SR - t0) / (d * 1.6))
    return under(hp(o, lo, 2), hi, 2)

# ------------------------------------------------------------------ feet
EARTH = ['Crumple Thick Plastic 2', 'Crumple Thick Plastic 3', 'Rip and Tear 2', 'Guiro_Slow_rr2_Mid', 'Crinkle Plastic 8', 'Big Crackle']
BLADES = ['Paper Flutter 3', 'Paper Flutter', 'Crinkle Wheeze', 'LShaker_Shake1U_rr1_Mid', 'Rip and Tear 2', 'Scratchy Fabric 2']
SEEDS = ['LShaker_Shake1D_rr2_Mid', 'LShaker_Shake1U_rr1_Mid', 'LShaker_Shake1D_rr3_Mid', 'LShaker_Hit_rr1_Mid', 'Caress the Melon']
HEEL = ['Cajon_hit1_mp_rr1', 'Cajon_hit1_mp_rr2', 'Cajon_hit2_mp_rr1', 'Cajon_hit3_mp_rr1', 'Cajon_hit1_mp_rr2', 'Cajon_hit1_mp_rr1']
def heel(k, semis, top, t60): return die(lp(pitch(rec(HEEL[k]), semis + S6[k]), top), t60, 0.003)
# (how much of each lies under 120 Hz, to 300, 800, 2000, 5000, 10000 and over: between a soft shoe and a boot, by recordings of real steps)
@snd('step', 6)
def step(r, k):
    """Packed earth: the heel comes down on it, small stones and dry crumbs break under it, and again, less, under the ball of the foot."""
    return cut(shares(lay((tread(r, k, 5, 0.06, 1400, 2.0), 0.0, 0.7), (heel(k, 3, 2600, 0.05), 0.0, 0.6), (crumbs(r, EARTH, [(0.002, 0.020, 34, 1.0), (0.058, 0.026, 26, 0.6)], 400, 6500, uneven=0.55), 0.0, 1.0)), [5, 16, 27, 31, 16, 4.5, 0.5]), 0.20, 0.07)
@snd('step_grass', 6)
def step_grass(r, k):
    """Turf: it gives, and the blades brush the boot going down and coming up."""
    return cut(shares(lay((tread(r, k, 4, 0.06, 1100, 5.0), 0.004, 0.7), (soft(crumbs(r, BLADES, [(0.0, 0.034, 56, 1.0), (0.076, 0.034, 34, 0.55)], 500, 7500, (-5, 3), (4, 14), 0.45), 7), 0.0, 1.0)), [5, 13, 18, 27, 28, 8.5, 0.5]), 0.22, 0.09)
@snd('step_stone', 6)
def step_stone(r, k):
    """Flagstones: a leather heel, short and hard, then the sole with a little grit under it."""
    c = die(pitch(rec(['Knock the Melon 1', 'Knock the Melon 2', 'Knock the Melon 3'][k % 3]), 9 + S6[k]), 0.03); return cut(shares(room(lay((heel(k, 7, 5000, 0.035), 0.0, 1.0), (c, 0.0, 0.7), (crumbs(r, EARTH, [(0.0, 0.004, 8, 1.0)], 700, 8000, (-2, 5), (2, 5), 0.4), 0.0, 0.50), (crumbs(r, EARTH, [(0.0, 0.022, 14, 1.0)], 700, 7000, (-2, 5), (2, 6), 0.4), 0.050, 0.15)), 0.02, 0.14, 0.22, 5, 4500), [2, 14, 32, 34, 14, 3.5, 0.5]), 0.20, 0.08)
@snd('step_wood', 6)
def step_wood(r, k):
    """Floorboards: hollow under the heel, lighter under the toe, with the tap of the leather on them."""
    tap = lambda s: die(lp(pitch(rec(['Knock the Melon 2', 'Knock the Melon 1', 'Knock the Melon 3'][k % 3]), s + S6[k]), 5500), 0.022); return cut(shares(room(lay((heel(k, 2, 3400, 0.09), 0.0, 1.0), (heel((k + 2) % 6, 6, 4000, 0.05), 0.066, 0.24), (tap(12), 0.0, 0.62), (tap(15), 0.066, 0.11), (crumbs(r, EARTH, [(0.0, 0.010, 9, 1.0)], 700, 6000, uneven=0.4), 0.0, 0.22)), 0.015, 0.10, 0.18, 5, 3600), [7, 34, 33, 18, 7, 1, 0.1]), 0.22, 0.08)
@snd('step_sand', 6)
def step_sand(r, k):
    """Loose sand: hundreds of grains giving way under the foot and sliding back after it."""
    return cut(shares(lay((soft(crumbs(r, SEEDS, [(0.0, 0.050, 110, 1.0), (0.085, 0.045, 70, 0.6)], 400, 7000, (-14, -3), (2, 6), 0.4), 12), 0.0, 1.0), (tread(r, k, 3, 0.07, 900, 8), 0.004, 0.6)), [4, 9, 13, 26, 36, 11.5, 0.5]), 0.25, 0.1)
@snd('step_snow', 6)
def step_snow(r, k):
    """Dry snow: it packs under the boot, crunching, with a creak in it."""
    c = lp(hp(pitch(bit('Caress the Melon', [0.30, 0.42, 0.54, 1.56, 1.68, 1.80][k], 0.3, 0.02, 0.1), -8), 300), 4200)[:N(0.17)]
    return cut(shares(lay((swell(c, 0.05, 0.15, 1.0), 0.0, 0.55), (soft(crumbs(r, ['Crumple Thick Plastic 3', 'Crumple Thick Plastic 2', 'Crinkle Plastic 8', 'Rip and Tear 2'], [(0.0, 0.040, 70, 1.0), (0.075, 0.035, 40, 0.7)], 400, 5200, (-9, -2), (5, 13), 0.45), 9), 0.0, 1.0), (tread(r, k, 3, 0.07, 1000, 6), 0.004, 0.6)), [4, 12, 25, 33, 21, 4.5, 0.5]), 0.24, 0.09)
@snd('step_wet', 6)
def step_wet(r, k):
    """Bog: the foot goes in with a splash, and comes out again with a suck."""
    return cut(shares(lay((tread(r, k, 3, 0.07, 1100, 3), 0.0, 0.6), (goosh(k, 0.16, 1 + S6[k], 4200), 0.004, 0.62), (crumbs(r, ['brook', 'water'], [(0.0, 0.030, 44, 1.0), (0.10, 0.036, 28, 0.7)], 500, 8000, (-3, 6), (4, 12), 0.6), 0.0, 0.85), (soft(die(lp(pitch(rec('Bottle Pop 2'), -5 + S6[k]), 3000), 0.05), 2), 0.115, 0.34)), [6, 18, 25, 28, 17, 5.5, 0.5]), 0.26, 0.1)

# ------------------------------------------------------------------ gathering
@snd('chop', 6)
def chop(r, k):
    """An axe set into a trunk: a big warm block of wood, struck with something soft."""
    a = soft(die(lp(pitch(rec(['LogDrumHi_MedM_v1_rr1_Sum', 'LogDrumLo_MedM_v2_rr1_Sum', 'LogDrumHi_MedM_v1_rr1_Sum'][k % 3]), [4, 5, 2, 5, 3, 6][k]), 900), 0.14), 1.5); b = soft(die(lp(pitch(rec(['Cajon_hit1_mp_rr1', 'Cajon_hit1_mp_rr2'][k % 2]), S6[k]), 1700), 0.10), 1.5); c = lp(pitch(bit('Rip and Tear 2', 0.83 + 0.02 * k, 0.12, 0.002, 0.05), -4), 1900)
    return cut(room(lay((a, 0.0, 0.9), (b, 0.0, 0.9), (cover(k, -1, 0.08, 1100), 0.0, 0.5), (die(c, 0.08), 0.008, 0.16)), wet=0.05), 0.20, 0.09)
@snd('mine', 6)
def mine(r, k):
    """A pick on a rock out of doors: a round knock, with the least ring of iron in it."""
    s = [0.0, 1.6, -1.4, 0.8, 2.4, -0.7][k]; tock = die(lp(pitch(rec(['Claves1_Hit_v1_rr1_Mid', 'Claves1_Hit_v2_rr1_Mid'][k % 2]), -12.0 + s), 2300), 0.06); iron = die(lp(pitch(rec('BrakeDrum1_YarnM_v%d_rr1_Mid' % (1 + k % 3)), -7 + s), 2000), 0.09)
    return cut(room(lay((soft(tock, 1.4), 0.0, 1.0), (soft(die(lp(pitch(rec('Cajon_hit1_mp_rr2'), s), 1500), 0.08), 1.5), 0.0, 0.8), (soft(iron, 1.5), 0.0, 0.26), (grit(r, k, -4, 2800, 0.07, 4), 0.014, 0.12)), wet=0.07), 0.18, 0.08)
@snd('tool_swing', 5)
def tool_swing(r, k):
    """The axe or the pick going through the air: hardly there."""
    return cut(soft(air(['Classic Swish 1', 'Classic Swish 3', 'Gentle Swish', 'Swish 1', 'Classic Swish 2'][k], -7 + [0, 1, 0, -1, -2][k], 1300, 0.2), 20), 0.20, 0.1)
@snd('chop_board', 4)
def chop_board(r, k):
    """An axe through a board: the blow, and the fibers going."""
    s = S6[k]; return cut(room(lay((die(lp(pitch(rec('Cajon_hit1_f_rr%d' % (1 + k % 2)), -1 + s), 2200), 0.12), 0.0, 1.0), (die(lp(pitch(rec('LogDrumHi_MedM_v2_rr1_Sum'), 4 + s), 1100), 0.14), 0.0, 0.7), (die(lp(pitch(bit('Rip and Tear 2', 0.83 + 0.03 * k, 0.2, 0.001, 0.08), -2), 3200), 0.13), 0.006, 0.4), (twig(-8 + s, 0.05, k, 2400), 0.03, 0.3)), wet=0.07), 0.26, 0.11)
@snd('rock_hit', 4)
def rock_hit(r, k):
    """Something hard on rock, and the chips."""
    s = S6[k]; return cut(room(lay((die(lp(pitch(rec('Claves1_Hit_v2_rr1_Mid'), -11 + s), 2800), 0.07), 0.0, 1.0), (die(lp(pitch(rec('Cajon_hit1_f_rr1'), -2 + s), 1800), 0.09), 0.0, 0.8), (die(lp(pitch(rec('BrakeDrum1_Hammer_v1_rr1_Mid'), -6 + s), 3200), 0.06), 0.0, 0.22), (rubble(r, 0.2, 7, 0.03, 3000), 0.0, 0.3)), wet=0.08), 0.30, 0.12)
@snd('rustle', 5)
def rustle(r, k):
    """A bush brushed through."""
    a = lp(hp(pitch(bit(['Paper Scraps', 'Paper Flutter 3', 'Paper Scraps', 'Paper Flutter', 'Paper Scraps'][k], [0.08, 0.0, 1.42, 0.04, 2.24][k], 0.42, 0.03, 0.18), -3), 260), 4000); b = grit(r, k, -2, 3600, 0.2, 30); return cut(lay((a, 0.0, 1.0), (b, 0.04, 0.35), (twig(-3 + S6[k], 0.03, k, 2600), 0.10, 0.14)), 0.38, 0.16)

# ------------------------------------------------------------------ creatures
@snd('cry_growl', 4)
def cry_growl(r, k): return cut(room(lay((rub('bassdrum_rub10', [0.3, 1.0, 1.8, 2.6][k], 0.52, 4 + S6[k], 1100), 0.0, 1.0), (tremble(bend(cat([14, 17, 15, 14][k], [0.4, 0.5, 0.9, 0.9][k], 0.5, -15 + S6[k], 1800), 0, -3), 29, 0.6), 0.02, 0.8)), wet=0.06), 0.56, 0.2)
@snd('cry_chirp', 5)
def cry_chirp(r, k):
    """A small bird: a clay ocarina played far too fast."""
    a = [88, 91, 86, 93, 89][k]; L = []; t = 0.0
    for i in range([2, 3, 2, 3, 2][k]): L.append((bend(lp(note('ocarina', a + [0, 2, -1][i] + r.uniform(-0.4, 0.4), 0.09), 7000), -2 + r.uniform(-1, 1), 4 + r.uniform(-1, 2))[:N(0.055)], t, [0.8, 1.0, 0.7][i])); t += r.uniform(0.055, 0.075)
    return cut(room(lay(*[(fade_ends(x, 0.004, 0.02), t, g) for x, t, g in L]), wet=0.10), 0.26, 0.08)
@snd('cry_hiss', 4)
def cry_hiss(r, k): return cut(lay((swell(tremble(lp(hp(bit('Air Vent', 6 + 4 * k, 0.5), 1200), 7500), 27, 0.45), 0.07, 0.42), 0.0, 1.0), (die(lp(rec('Cabasa1_Rub_v%d_rr1_Mid' % (1 + k % 2)), 7000), 0.2), 0.0, 0.35)), 0.46, 0.18)
@snd('cry_bloop', 4)
def cry_bloop(r, k): return cut(room(lay((bend(lp(note('recorder', 52 + S6[k], 0.5), 900), 0, 7)[:N(0.3)], 0.0, 0.8), (goosh(k, 0.4, -6 + S6[k], 1800), 0.0, 0.9), (die(lp(pitch(rec('Bottle Pop 2'), -8 + S6[k]), 1200), 0.09), 0.26, 0.7)), wet=0.07), 0.46, 0.16)
@snd('cry_rumble', 3)
def cry_rumble(r, k): return cut(room(lay((gravel([0.28, 2.16, 0.9][k], 0.95, -7, 900), 0.0, 1.0), (bend(horn('Didgeridoo1_Sus%d_Main' % [2, 3, 8][k], 0.4, 0.95, -5, 800), 0, -2), 0.0, 0.9), (die(lp(pitch(rec('Claves1_Hit_v1_rr1_Mid'), -17), 1300), 0.09), 0.12, 0.4), (die(lp(pitch(rec('Claves1_Hit_v2_rr1_Mid'), -19), 1300), 0.09), 0.44, 0.35)), wet=0.08), 1.0, 0.35)
@snd('cry_squeak', 4)
def cry_squeak(r, k): return cut(room(lay((bend(cat([9, 1, 3, 10][k], [0.24, 0.30, 0.34, 0.12][k], 0.12, 9 + S6[k], 7000), -2, 4), 0.0, 1.0), (bend(cat([9, 1, 3, 10][k], [0.42, 0.52, 0.56, 0.32][k], 0.11, 10 + S6[k], 7000), 3, -3), 0.13, 0.8)), wet=0.07), 0.28, 0.1)
@snd('c_hurt', 5)
def c_hurt(r, k):
    """A creature struck: a soft slap on its hide."""
    return cut(lay((flesh(r, k, -4 + S6[k], 0.08), 0.0, 0.8), (die(lp(pitch(rec('Knock the Melon %d' % (1 + k % 3)), 5 + S6[k]), 900), 0.09), 0.0, 1.0)), 0.16, 0.07)
@snd('c_die', 3)
def c_die(r, k):
    """It falls, and lies there."""
    s = [0, -2, 1.5][k]; return cut(lay((die(lp(pitch(rec('Big Thump'), 2 + s), 900), 0.2), 0.0, 1.0), (drum('HDrumL_HitMuted_v3_rr%d_Sum' % (1 + k % 2), -2 + s, 0.2, 500), 0.0, 0.8), (die(lp(pitch(rec('Good Thunk'), -7 + s), 900), 0.12), 0.13, 0.4), (swell(lp(pitch(bit('Plop - Airy 1', 0.06, 0.5), -10), 1300), 0.05, 0.4), 0.05, 0.35), (grit(r, k, -8, 1900, 0.25, 30), 0.03, 0.2)), 0.50, 0.24)
@snd('hatch', 2)
def hatch(r, k):
    """An egg giving way: a crack, another, and it opens."""
    def shell(n, s): return die(lp(pitch(rec(['Small Can - Dent 1', 'Big Cube - Click 1', 'Small Crushed Can - Flick Tab 2'][n % 3]), s), 5200), 0.045)
    return cut(room(lay((shell(0, -2), 0.0, 0.7), (shell(1, -5), 0.012, 0.5), (shell(0, 1), 0.24, 0.8), (shell(2, -4), 0.255, 0.6), (lp(pitch(bit('Rip and Tear 2', 0.84, 0.2, 0.002, 0.08), 3), 4600), 0.46, 0.6), (shell(1, -3), 0.46, 0.8), (shell(2, 0), 0.50, 0.6), (bend(cat([9, 3][k], [0.30, 0.34][k], 0.14, 10, 7000), -3, 3), 0.62, 0.55)), wet=0.08), 0.86, 0.16)
