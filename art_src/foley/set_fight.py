"""The hero in a fight, magic, and the tunes. Swings are sticks and ropes going through the air; blows are a melon struck, slapped and torn, over a hand drum; steel is kitchen knives
and an anvil. Magic is made of the shop's own things too: pages riffled, a saw blade bent until it sings, a wet finger on a wine glass, never a synthesizer.
The tunes are the game's own figure (two knocks and an answer), played on thumb pianos, a balafon, a harp and frame drums."""
from kit import *
from reg import snd
from set_shop import cover, knock, tines, stamp, sheet, coin

def air(name, semis=0.0, top=4200, d=None, a=0.0): x = lp(pitch(rec(name, a), semis), top); return fade_ends(x[:N(d)] if d else x, 0.003, 0.06)
def flesh(r, k, semis=0.0, t60=0.12): return die(lp(pitch(rec(['Slap the Melon 1', 'Slap the Melon 2', 'Slap the Melon 3', 'Thunk 2'][k % 4]), semis), 3200), t60, 0.006)
def drum(name, semis=0.0, t60=0.2, top=500): return soft(die(lp(pitch(rec(name), semis), top), t60, 0.01), 1.0)
def steel(semis=0.0, t60=0.25, k=0, top=7000): return die(lp(hp(pitch(rec('Big Knife - Tap %d' % (1 + k % 3)), semis), 600), top), t60)
def saw(name, t, d, semis=0.0, top=3600): return lp(pitch(bit(name, t, d * 2 ** (semis / 12.0), 0.004, 0.08), semis), top)
def swell(x, rise, d, p=1.6): n = len(x); return x * env(n / SR, [(0, 0), (min(rise, n / SR * 0.9), 1), (n / SR, 0)], p)[:n] if d is None else swell(x[:N(d)], rise, None, p)
def glass(midi, d, rise=0.2, k=0):
    """A wet finger round the rim of a wine glass."""
    base = [62.5, 66.0, 70.0, 74.0]; nm = ['glass1_D#4_Fast_1_main', 'glass2_F#4_Fast_1_Main', 'glass3_A#4_Fast_1_Main', 'glass4_D5_Fast_1_Main']; i = int(np.argmin([abs(GL[n] - midi) for n in nm])); x = pitch(bit(nm[i], 0.8 + 0.6 * k, d * 2 ** ((midi - GL[nm[i]]) / 12.0) + 0.1, 0.01, 0.05), midi - GL[nm[i]]); return swell(x, rise, d, 1.2)
class _GL(dict):
    def __missing__(s, n): s[n] = 12 * np.log2(f0(raw(n)[N(1.0):N(1.6)], 200, 1400) / 440.0) + 69; return s[n]
GL = _GL()
def rubble(r, d, n, first=0.03, top=2600, lo=-14, hi=-4):
    """Stones and splinters coming down."""
    N_ = ['Claves1_Hit_v1_rr1_Mid', 'wood_click_f_rr1', 'Cajon_hit1_mp_rr2', 'wood_click3_vl1', 'Small Cube - Drop 1']; L = []
    for i in range(n): t = first + d * r.random() ** 1.7; L.append((die(lp(pitch(rec(pick(r, N_)), r.uniform(lo, hi)), top), r.uniform(0.04, 0.08)), t, r.uniform(0.15, 0.8) * (1 - 0.7 * t / (d + first))))
    return place(*L)
def dust(semis, d, top=2000, k=0): return swell(lp(pitch(rec(['LShaker_Shake1U_rr1_Mid', 'LShaker_Shake1D_rr2_Mid', 'LShaker_Shake1D_rr3_Mid'][k % 3]), semis), top), 0.03, d, 1.0)

# ------------------------------------------------------------------ swings
@snd('swing1', 4, -21.5)
def swing1(r, k): return cut(lay((air(['Swish 4', 'Slash', 'Classic Swish 2', 'Swish 5'][k], [2, 0, 3, 3][k], 4600), 0.0, 1.0), (air('Whistle 3', 3 + k, 5200), 0.01, 0.16)), 0.26, 0.10)
@snd('swing2', 4, -21.5)
def swing2(r, k): return cut(lay((air(['Swish 5', 'Swish 1', 'Swish 4', 'Classic Swish 1'][k], [0, 1, -1, 1][k], 4200), 0.0, 1.0), (air('Whistle 2', 5 + k, 4200), 0.01, 0.16)), 0.26, 0.10)
@snd('swing3', 4, -20.5)
def swing3(r, k): return cut(lay((air(['Swish 6', 'Swish 2', 'Classic Swish 3', 'Swish 3'][k], [-1, -2, -2, -1][k], 3800), 0.0, 1.0), (air('Woom 2', 5, 700, 0.3), 0.03, 0.35)), 0.38, 0.14)
@snd('swing_heavy', 3, -19.5)
def swing_heavy(r, k): return cut(lay((air(['Swish 3', 'Swish 6', 'Swish 2'][k], [-7, -8, -7][k], 2400), 0.0, 1.0), (air(['Woom 3', 'Woom 2', 'Woom 3'][k], [2, 3, 0][k], 600, 0.5), 0.04, 0.7), (air('Page Turn 3', -10, 1200, 0.2, 0.7), 0.16, 0.14)), 0.52, 0.2)
@snd('dash', 3, -22.0)
def dash(r, k):
    """The boot off the ground, and the coat after it."""
    scuff = die(lp(pitch(rec('HDrumS_Hand_v1_rr1_Sum'), -3 + k), 2600), 0.11); return cut(lay((scuff, 0.0, 0.5), (cover(k, 0, 0.07, 900), 0.0, 0.5), (air(['Gentle Swish', 'Classic Swish 3', 'Classic Swish 1'][k], -3, 2600), 0.02, 0.9)), 0.34, 0.14)

# ------------------------------------------------------------------ blows
@snd('hit', 5, -15.0)
def hit(r, k):
    s = [0, 1.5, -1.5, 0.8, -0.7][k]; return cut(lay((flesh(r, k, -3 + s, 0.09), 0.0, 1.0), (drum(['HDrumS_HitMuted_v2_rr1_Sum', 'HDrumS_HitMuted_v2_rr2_Sum', 'HDrumS_HitMuted_v3_rr1_Sum'][k % 3], -2 + s, 0.12, 900), 0.0, 0.8), (die(lp(rec('Thunk 1'), 1500), 0.06), 0.0, 0.5)), 0.18, 0.08)
@snd('crit', 3, -13.5)
def crit(r, k):
    """The blow that goes home: deeper, something tears, and the steel says so."""
    s = [0, -1.2, 1.0][k]; return cut(room(lay((flesh(r, k + 1, -5 + s, 0.14), 0.0, 1.0), (drum('BDrumNew_hit_v3_rr%d_Sum' % (1 + k % 2), 2 + s, 0.2, 420), 0.0, 1.0), (die(lp(bit('Rip and Tear 2', 0.83 + 0.02 * k, 0.16, 0.002, 0.06), 3600), 0.14), 0.012, 0.42), (steel(-6 + s, 0.22, k, 5200), 0.004, 0.22)), wet=0.08), 0.34, 0.14)
@snd('hurt', 4, -14.0)
def hurt(r, k):
    """You are hit: it lands in the body, and the breath goes out."""
    s = [0, -1.5, 1.2, -0.6][k]; breath = swell(lp(pitch(bit('Plop - Wheeze 1', 0.08, 0.3, 0.01, 0.1), -7), 1500), 0.03, 0.18); return cut(lay((drum('TomH_HitM_v2_rr%d_Mid' % (1 + k % 2), -4 + s, 0.18, 600), 0.0, 1.0), (flesh(r, k, -7 + s, 0.10), 0.0, 0.6), (die(lp(pitch(rec('Knock the Melon 1'), 2 + s), 900), 0.12), 0.0, 0.6), (breath, 0.05, 0.16)), 0.27, 0.12)
@snd('block', 4, -15.5)
def block(r, k):
    """Taken on the guard: oak with an iron band."""
    s = [0, 1.2, -1.2, 0.6][k]; return cut(room(lay((die(lp(pitch(rec('Cajon_hit1_f_rr%d' % (1 + k % 2)), -2 + s), 2200), 0.10), 0.0, 1.0), (die(lp(pitch(rec('BrakeDrum1_Hammer_v%d_rr1_Mid' % (1 + k % 3)), -5 + s), 3400), 0.075), 0.0, 0.42), (die(lp(pitch(rec('Thunk 2'), -3 + s), 1600), 0.08), 0.0, 0.6)), wet=0.07), 0.22, 0.1)
@snd('parry', 3, -14.0)
def parry(r, k):
    """Steel turned aside by steel: it slides, and both blades are left singing."""
    s = [0, 0.8, -0.7][k]; slide = die(lp(pitch(bit('Big Knife - Unsheath 2', 0.24, 0.24, 0.002, 0.1), -2 + s), 6200), 0.22); return cut(room(lay((die(lp(rec('Hammer Strike'), 1800), 0.05), 0.0, 0.5), (steel(-3 + s, 0.55, 0, 6000), 0.0, 0.7), (steel(-7.6 + s, 0.62, 1, 5200), 0.004, 0.5), (slide, 0.01, 0.42)), wet=0.10, t60=0.25), 0.72, 0.35)
@snd('thud', 4, -15.0)
def thud(r, k):
    """Something heavy comes down on earth."""
    s = [0, -2, 1.5, -1][k]; return cut(lay((drum('BDrumNew_hit_v3_rr%d_Sum' % (1 + k % 2), s, 0.18, 500), 0.0, 1.0), (die(lp(pitch(rec('Big Thump', 0.0), s), 900), 0.16), 0.0, 0.8), (dust(-9, 0.2, 1700, k), 0.012, 0.2)), 0.30, 0.14)
@snd('boom', 3, -13.0)
def boom(r, k):
    """A blast: the crack, the ground, and what comes down after."""
    s = [0, -1.5, 1][k]; return cut(room(lay((drum('bassdrum_hit_f', 3 + s, 0.9, 260), 0.0, 1.0), (drum('BDrumNew_hit_v7_rr%d_Sum' % (1 + k % 2), -2 + s, 0.35, 900), 0.0, 0.9), (die(lp(pitch(rec('Hammer Strike'), -7 + s), 2400), 0.16), 0.0, 0.55), (swell(lp(pitch(rec('OceanDrum_Sus_1_Mid', 3 + 2 * k, 7 + 2 * k, False), -13), 700), 0.04, 0.9, 1.2), 0.02, 0.5), (rubble(r, 0.75, 18, 0.16), 0.0, 0.30), (dust(-10, 0.8, 1600, k), 0.08, 0.22)), size=0.03, wet=0.18, t60=0.5, dark=1400), 1.25, 0.5)

# ------------------------------------------------------------------ what is about to happen
@snd('telegraph', 3, -19.5)
def telegraph(r, k):
    """Something is drawing back to strike: a drumhead rubbed with a thumb, groaning upwards."""
    x = lp(pitch(bit(['bassdrum_rub10', 'bassdrum_rub12', 'bassdrum_rub10'][k], [0.3, 0.6, 1.4][k], 0.5, 0.02, 0.05), [7, 8, 6][k]), 1100); a = air('Swish 2', -3, 2600)[::-1]; return cut(lay((swell(x, 0.24, 0.36), 0.0, 1.0), (swell(a, 0.26, 0.34), 0.0, 0.4)), 0.38, 0.1)
@snd('glint', 3, -18.5)
def glint(r, k):
    """The blow is about to land: a blade's edge, for an instant."""
    return cut(lay((die(hp(lp(pitch(bit(['Big Knife - Unsheath 1', 'Small Knife - Unsheath 2', 'Big Knife - Unsheath 2'][k], [1.27, 0.37, 0.235][k], 0.16, 0.001, 0.06), 1), 9000), 1400), 0.11), 0.0, 1.0), (steel(4 + k, 0.10, k, 9000), 0.0, 0.5)), 0.15, 0.07)
@snd('shoot', 4, -17.5)
def shoot(r, k):
    """A crossbow: the catch lets go, the string slaps, the bolt is gone."""
    return cut(lay((die(lp(pitch(rec(['Spring Loaded Plastic 4', 'Spring Loaded Plastic 1', 'Spring Loaded Blade 1', 'Spring Loaded Blade 2'][k]), [-3, -1, -9, -8][k]), 2800), 0.09), 0.0, 0.8), (die(note('strum', 50 + k, 0.3), 0.10), 0.0, 0.55), (die(lp(rec('Thunk 2'), 1700), 0.06), 0.0, 0.6), (air(['Slash', 'Swish 4', 'Slash', 'Swish 5'][k], 5, 5200), 0.012, 0.45)), 0.24, 0.1)

# ------------------------------------------------------------------ magic
@snd('blink', 2, -18.5)
def blink(r, k):
    """Gone in a flurry of paper: the pages rush in, a cork, and one sheet left turning in the air."""
    a = lp(bit('Riffle Turn Page 2', [1.68, 3.50][k], 0.34, 0.01, 0.05), 5200)[::-1]; pop = die(lp(pitch(rec('Bottle Pop 1'), -6 - k), 1900), 0.08); b = sheet('Paper Flutter', 0.04, 0.4, 3600, 0.02, 0.2); return cut(room(lay((swell(a, 0.27, 0.32), 0.0, 0.8), (pop, 0.30, 1.0), (drum('HDrumS_HitMuted_v2_rr1_Sum', 0, 0.14, 700), 0.30, 0.6), (b, 0.36, 0.28)), wet=0.08), 0.85, 0.3)
@snd('ward', 2, -17.5)
def ward(r, k):
    """A ward raised: a saw blade bent until it hums, and a glass sung under it."""
    s = [0, -2][k]; w = saw('Wobble 05', 0.0, 1.3, -3 + s, 2400); return cut(room(lay((drum('HDrumL_Hit_v2_rr1_Sum', s, 0.4, 500), 0.0, 0.7), (die(w, 1.2, 0.2), 0.0, 0.8), (glass(66 + s, 1.3, 0.25), 0.02, 0.55), (glass(73 + s, 1.2, 0.35), 0.05, 0.3)), wet=0.14, t60=0.45), 1.5, 0.7)
@snd('heal', 2, -17.0)
def heal(r, k):
    """Mending: a bow drawn slowly over two strings, breathed in and out, and a harp touched twice."""
    s = [0, 2][k]; a = swell(note('psaltery', 76 + s, 1.6), 0.55, 1.5, 1.4); b = swell(note('psaltery', 69 + s, 1.6), 0.45, 1.6, 1.4); return cut(room(lay((lp(b, 3000), 0.0, 0.8), (lp(a, 3200), 0.12, 0.5), (note('harp', 57 + s, 1.4, 1.2), 0.04, 0.55), (note('harp', 64 + s, 1.4, 1.2), 0.46, 0.45), (swell(lp(bit('Air Vent', 8.0, 1.5), 900), 0.5, 1.5), 0.0, 0.2)), wet=0.16, t60=0.5), 1.8, 0.8)
@snd('summon', 3, -16.5)
def summon(r, k):
    """A creature called out of its card: the deck riffled, a roll on the big drum, and it stands there."""
    s = [0, -2, 2][k]; rif = lp(bit(['Riffle Turn Page 1', 'Riffle Turn Page 2', 'Riffle Turn Page 1'][k], [1.52, 0.78, 3.12][k], 0.5, 0.02, 0.1), 5000); roll = lp(pitch(rec('bassdrum_cresc_short', 0.0, 3.0), 8), 420); i = int(np.argmax(np.abs(roll))); roll = roll[max(0, i - N(0.62)):i + N(0.02)]
    return cut(room(lay((rif, 0.0, 0.42), (fade_ends(roll, 0.2, 0.01), 0.04, 0.6), (drum('BDrumNew_hit_v5_rr%d_Sum' % (1 + k % 2), s, 0.4, 500), 0.64, 1.0), (note('balafon', 57 + s + 12, 0.7, 0.5), 0.645, 0.42), (note('harp', 45 + s, 1.2, 0.9), 0.64, 0.5), (tines(64 + s, 1.0, 0.7), 0.66, 0.34), (dust(-8, 0.4, 2000, k), 0.66, 0.16)), size=0.02, wet=0.14, t60=0.45), 1.6, 0.6)
@snd('infuse', 2, -16.0)
def infuse(r, k):
    """Essence worked into a card: it circles in like sand in a bowl, two glasses hum, and the stamp comes down on it."""
    s = [0, -2][k]; d = 1.25; x = lp(pitch(rec('OceanDrum_Sus_2_Mid', 2 + 3 * k, 6 + 3 * k, False), -5), 3000)[:N(d)]; t = T(d); x = x * (0.55 + 0.45 * np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, d], [2.0, 6.5])) / SR)) * env(d, [(0, 0), (0.9, 1), (d, 0.5)], 1.3)
    return cut(room(lay((x, 0.0, 0.55), (glass(66 + s, 1.5, 1.0), 0.0, 0.45), (glass(71 + s, 1.3, 0.9, 1), 0.2, 0.35), (stamp(r, k, -2), 1.24, 1.0), (drum('HDrumL_Hit_v2_rr1_Sum', -2, 0.4, 500), 1.24, 0.6), (tines(64 + s, 1.0, 0.8), 1.255, 0.55), (tines(69 + s, 1.0, 0.8), 1.265, 0.45)), wet=0.13, t60=0.4), 2.1, 0.7)

# ------------------------------------------------------------------ the tunes: two knocks and an answer
def big(k=0): return lay((drum('HDrumL_Hit_v3_rr%d_Sum' % (1 + k % 2), 0, 0.6, 700), 0.0, 1.0), (drum('BDrumNew_hit_v3_rr1_Sum', 0, 0.3, 300), 0.0, 0.6))
def tap(k=0): return drum('HDrumS_Hit_v2_rr%d_Sum' % (1 + k % 2), 0, 0.22, 1600)
def strum(L, gap=0.022, fam='harp', t60=1.4): return place(*[(note(fam, m, 1.8, t60), i * gap, 1.0 - 0.05 * i) for i, m in enumerate(L)])
@snd('level_up', 1, -15.0)
def level_up(r, k):
    """The big drum twice, and the whole band answers, strummed from the top down. Then once more, softer, with the last word left to the thumb piano."""
    A = lay((big(), 0.0, 0.9), (strum([76, 71, 69, 64, 57, 45]), 0.0, 0.8), (tines(69, 1.6, 1.2), 0.03, 0.6), (tines(64, 1.6, 1.2), 0.045, 0.5), (note('balafon', 76, 0.8, 0.5), 0.0, 0.5), (note('balafon', 69, 0.8, 0.5), 0.02, 0.4), (rec('Tamb1_Hit_v1_rr1_Mid', 0, 0.3), 0.0, 0.08))
    return cut(room(lay((big(1), 0.0, 0.62), (big(), 0.17, 0.72), (A, 0.34, 1.0), (tap(), 0.80, 0.34), (tap(1), 0.92, 0.38), (tines(74, 1.2, 1.0), 1.04, 0.42), (tines(76, 1.4, 1.2), 1.20, 0.5), (note('harp', 52, 1.4, 1.2), 1.20, 0.4)), wet=0.13, t60=0.5), 2.5, 1.0)
@snd('win', 1, -15.0)
def win(r, k):
    """A match won: the figure, the figure a step higher, and home."""
    L = [(tap(0), 0.0, 0.5), (tap(1), 0.12, 0.55), (tines(69, 0.9, 0.6), 0.24, 0.75), (tines(64, 0.9, 0.6), 0.245, 0.5), (tap(0), 0.48, 0.5), (tap(1), 0.60, 0.55), (tines(71, 0.9, 0.6), 0.72, 0.75), (tines(66, 0.9, 0.6), 0.725, 0.5), (big(0), 0.96, 0.7), (big(1), 1.08, 0.75)]
    L += [(strum([81, 76, 73, 69, 64, 57, 45], 0.02), 1.20, 1.0), (tines(76, 1.6, 1.3), 1.22, 0.6), (tines(69, 1.6, 1.3), 1.235, 0.55), (note('balafon', 81, 0.8, 0.5), 1.20, 0.36), (note('balafon', 69, 0.8, 0.5), 1.21, 0.42), (big(0), 1.20, 0.8), (rec('Tamb1_Hit_v1_rr1_Mid', 0, 0.3), 1.20, 0.08)]
    return cut(room(lay(*L), wet=0.12, t60=0.5), 2.7, 1.0)
@snd('lose', 1, -16.0)
def lose(r, k):
    """A match lost: the two knocks, slower, and a cello plucked going down."""
    return cut(room(lay((tap(0), 0.0, 0.5), (tap(1), 0.22, 0.45), (note('cello_pluck', 57, 1.0, 0.9), 0.46, 0.8), (note('cello_pluck', 55, 1.0, 0.9), 0.80, 0.8), (note('cello_pluck', 50, 1.8, 1.6), 1.18, 1.0), (note('thumb_low', 62, 1.4, 1.0), 1.19, 0.25), (big(1), 1.18, 0.5)), wet=0.13, t60=0.45), 2.4, 1.0)
@snd('reward', 2, -16.0)
def reward(r, k):
    """Something good: two taps, an answer, and it is put in your hand."""
    s = [0, -2][k]; return cut(room(lay((tap(0), 0.0, 0.42), (tap(1), 0.11, 0.48), (tines(76 + s, 1.0, 0.8), 0.22, 0.75), (tines(69 + s, 1.0, 0.8), 0.226, 0.62), (note('balafon', 76 + s, 0.6, 0.35), 0.22, 0.42), (lp(rec('LShaker_Hit_rr1_Mid', 0, 0.2), 5200), 0.22, 0.14), (tines(74 + s, 0.9, 0.7), 0.44, 0.4), (tines(76 + s, 1.0, 0.9), 0.55, 0.45)), wet=0.11, t60=0.35), 1.35, 0.6)
@snd('tame_ok', 1, -15.0)
def tame_ok(r, k):
    """A relic brought back: a gong a long way down, a bowed bar over it, and the answer."""
    g = lp(rec('gong_mf', 0.0, 2.4), 1200); return cut(room(lay((soft(die(g, 2.2, 0.3), 4), 0.0, 1.0), (swell(note('bowed_vibes', 69, 1.6), 0.5, 1.5, 1.2), 0.05, 0.42), (tap(0), 0.62, 0.35), (tap(1), 0.74, 0.4), (tines(69, 1.3, 1.1), 0.86, 0.6), (tines(76, 1.3, 1.1), 0.87, 0.55), (strum([76, 69, 64, 57], 0.03), 0.86, 0.55)), wet=0.16, t60=0.6), 2.5, 1.0)
@snd('tame_fail', 2, -17.5)
def tame_fail(r, k):
    """It got away: two dull knocks, and something running off."""
    return cut(room(lay((knock(r, 2, -2 + k), 0.0, 0.8), (knock(r, 3, -4 + k, 0.12), 0.13, 1.0), (air('Classic Swish 1', -4, 2200), 0.24, 0.34)), wet=0.07), 0.58, 0.22)

# ------------------------------------------------------------------ bows, cannons, staffs
@snd('bow', 4, -18.5)
def bow(r, k):
    """An arrow loosed: the string slaps the wood and hums, the feathers go."""
    s = [0, 1, -1, 0.5][k]; return cut(lay((die(note('strum', 50 + s, 0.4), 0.20, 0.01), 0.0, 0.9), (die(lp(pitch(rec('Cajon_hit1_mp_rr1'), 3 + s), 2000), 0.07), 0.0, 0.7), (air(['Swish 4', 'Slash', 'Swish 5', 'Swish 1'][k], 2, 4200), 0.014, 0.5)), 0.30, 0.12)
@snd('draw', 3, -26.5)
def draw(r, k):
    """The bow bends: dry wood, tighter and tighter."""
    x = lp(pitch(bit('Small Cube - Squeeze 1', [0.0, 0.84, 1.84][k], 0.36, 0.02, 0.05), -7), 2200); y = lp(pitch(bit('bassdrum_rub12', 0.6 + 0.4 * k, 0.6, 0.05, 0.05), 9), 900); return cut(lay((swell(x, 0.36, 0.5, 1.0), 0.0, 1.0), (swell(y, 0.40, 0.5, 1.0), 0.0, 0.5)), 0.52, 0.12)
@snd('throw', 3, -20.5)
def throw(r, k):
    """An axe sent spinning on: a rope swung round, each turn a little farther off."""
    x = air(['Twirl Smol 1', 'Twirl Smol 5', 'Twirl Smol 4'][k], [3, 4, 3][k], 3000, 0.55, [0.2, 0.0, 0.1][k]); return cut(lay((x * np.linspace(1, 0.35, len(x)), 0.0, 1.0), (air('Slash', -2, 3200), 0.0, 0.5)), 0.5, 0.2)
@snd('catch', 3, -22.5)
def catch(r, k):
    """The handle home in the palm."""
    return cut(lay((die(lp(pitch(rec(['SoloClap_vl2', 'SoloClap_vl3', 'SoloClap_vl2'][k]), -5 + k), 2600), 0.07), 0.0, 0.8), (die(lp(rec('Thunk 1'), 1300), 0.08), 0.0, 0.8)), 0.17, 0.08)
@snd('cannon', 4, -15.0)
def cannon(r, k):
    """A hand cannon: the charge, the barrel, the smoke."""
    s = [0, -1, 1, -2][k]; return cut(room(lay((die(lp(pitch(rec('Hammer Strike'), -3 + s), 3600), 0.07), 0.0, 0.7), (drum('BDrumNew_hit_v7_rr%d_Sum' % (1 + k % 2), 3 + s, 0.22, 1200), 0.0, 1.0), (die(lp(pitch(rec('Bottle Pop 1'), -11 + s), 1200), 0.16), 0.0, 0.5), (drum('bassdrum_hit_mf1', 6 + s, 0.4, 260), 0.0, 0.6), (swell(lp(bit('Air Vent', 5 + k, 0.5), 1400), 0.04, 0.45), 0.03, 0.22)), size=0.02, wet=0.16, t60=0.35, dark=1800), 0.62, 0.26)
@snd('ram', 3, -23.5)
def ram(r, k):
    """Shot and wad pushed home, and the lock drawn back."""
    a = lp(pitch(bit('Big Knife - Sheath 2', 0.72, 0.26, 0.02, 0.05), -8 + k), 2200); return cut(lay((a, 0.0, 0.5), (die(lp(pitch(rec('Big Cube - Drop 1'), -4 + k), 2000), 0.08), 0.18, 0.9), (die(lp(rec('Pipe Wrench 1', 0.22), 3800), 0.05), 0.29, 0.4)), 0.38, 0.1)
@snd('cast', 4, -19.5)
def cast(r, k):
    """A bolt leaves the staff: the saw blade let go, wop, with a breath behind it and a glass over it."""
    s = [0, 2, -2, 3][k]; w = saw('Wop 02', 0.0, 0.5, 2 + s, 2600); return cut(room(lay((die(w, 0.4), 0.0, 1.0), (saw('Flick 01', 0.0, 0.5, -2 + s, 2400), 0.0, 0.35), (air('Woom 2', 4 + s, 900, 0.4), 0.0, 0.55), (glass(74 + s, 0.5, 0.05), 0.03, 0.26)), wet=0.10, t60=0.3), 0.66, 0.3)
@snd('spark', 4, -22.5)
def spark(r, k):
    """A wand's spark: a tin tongue plucked, and the flick of a card."""
    s = [0, 3, -2, 5][k]; return cut(room(lay((die(lp(pitch(rec('Small Can - Pluck Tab %d' % (1 + k % 2)), 4 + s), 4600), 0.16), 0.0, 0.9), (sheet('Riffle Turn Page 1', [1.53, 1.97, 2.31, 3.13][k], 0.06, 6500), 0.0, 0.5), (air('Slash', 6, 5200), 0.01, 0.3)), wet=0.09, t60=0.25), 0.34, 0.16)
@snd('burst', 3, -16.0)
def burst(r, k):
    """Magic let go all at once: a skin struck, a sheet torn through, and scraps coming down."""
    s = [0, -2, 1.5][k]; return cut(room(lay((drum('BDrumNew_hit_v5_rr%d_Sum' % (1 + k % 2), 2 + s, 0.3, 700), 0.0, 1.0), (die(lp(pitch(rec('Rip and Tear 1', 0.0, 0.5), -3 + s), 3600), 0.26), 0.0, 0.6), (saw('Wop 01', 0.0, 0.7, s, 1800), 0.0, 0.5), (sheet('Paper Scraps', [0.08, 1.42, 2.24][k], 0.7, 4200, 0.02, 0.4), 0.14, 0.20), (sheet('Paper Flutter 3', 0.0, 0.6, 3200, 0.02, 0.3), 0.18, 0.18)), size=0.02, wet=0.14, t60=0.4), 1.05, 0.45)
@snd('ray', 3, -17.0)
def ray(r, k):
    """A beam: a cymbal bowed at its edge over a low string, held for a moment."""
    s = [0, 2, -2][k]; d = 1.05; a = swell(lp(pitch(rec('susCymb1_bow_7', 0.8 + 0.7 * k, 3.4 + 0.7 * k), s), 3600), 0.06, d, 0.8); b = swell(lp(note('cello', 50 + s, d + 0.2), 1800), 0.03, d, 0.8); return cut(room(lay((a, 0.0, 0.7), (b, 0.0, 0.9), (die(lp(pitch(rec('Hammer Strike'), -4), 1600), 0.10), 0.0, 0.5), (swell(lp(bit('Air Vent', 12 + k, d), 1600), 0.1, d), 0.0, 0.25)), wet=0.13, t60=0.4), 1.15, 0.4)
@snd('goo', 4, -16.0)
def goo(r, k):
    """A great weight of jelly coming down: a melon struck, and then everything in it moving."""
    s = [0, -1.5, 1, -2.5][k]; g = lp(pitch(bit(['Uncomfortable Gooshy Sounds 1', 'Uncomfortable Gooshy Sounds 3', 'Uncomfortable Gooshy Sounds 1', 'Uncomfortable Gooshy Sounds 3'][k], [0.05, 0.52, 1.66, 2.70][k], 0.42, 0.004, 0.18), -5 + s), 2400); return cut(lay((die(lp(pitch(rec('Knock the Melon 1'), -4 + s), 700), 0.22), 0.0, 1.0), (flesh(r, k, -9 + s, 0.2), 0.0, 0.6), (g, 0.03, 0.62), (drum('HDrumL_HitMuted_v3_rr1_Sum', -4 + s, 0.25, 400), 0.0, 0.7)), 0.56, 0.24)
