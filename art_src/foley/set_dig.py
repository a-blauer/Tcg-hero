"""The digging test: a pick going into earth and stone, what breaks, what comes loose, and a wall that gives way into a cavern.
A blow is heard thousands of times: soft at the front, low, short, and never the same twice. Earth is the palm of a hand on a big frame drum and a seed shaker played an octave
down; stone is a hand on a wooden box, claves in a closed fist and a few of the shaker's seeds; what falls is the shaker and the balls of an ocean drum."""
from kit import *
from reg import snd
from set_life import crumbs as grains, EARTH, heel      # (1.29.1: what breaks is dozens of tiny real cracks, as under a boot)

MUTED = ['HDrumL_HitMuted_v2_rr1_Sum', 'HDrumL_HitMuted_v2_rr2_Sum', 'HDrumL_HitMuted_v3_rr1_Sum', 'HDrumL_HitMuted_v3_rr2_Sum']
SEEDS = ['LShaker_Shake1D_rr2_Mid', 'LShaker_Shake1D_rr3_Mid', 'LShaker_Shake1U_rr1_Mid', 'LShaker_Shake1U_rr4_Mid', 'LShaker_Hit_rr1_Mid', 'LShaker_Hit_rr2_Mid']
def crumbs(r, semis, top, t60, a=2.0): return soft(die(lp(pitch(rec(pick(r, SEEDS)), semis + r.uniform(-1.2, 1.2)), top, 3), t60, 0.01), a)
def pebble(r, lo=-14, hi=-5): return die(pitch(rec(pick(r, ['Claves1_Hit_v1_rr1_Mid', 'wood_click_f_rr1', 'wood_click_mp', 'Claves1_Hit_v2_rr1_Mid', 'wood_click3_vl1'])), r.uniform(lo, hi)), r.uniform(0.03, 0.07))
def falling(r, d, n, first=0.02, lo=-14, hi=-5):
    """Bits of stone coming to rest: many close together at first, then a few."""
    out = []
    for i in range(n): t = first + d * r.random() ** 1.9; out.append((lp(pebble(r, lo, hi), 3400), t, r.uniform(0.12, 0.7) * (1 - 0.7 * t / (d + first))))
    return place(*out)

@snd('dig_soil', 6)
def dig_soil(r, k):
    body = soft(die(lp(pitch(rec(MUTED[k % 4]), [-1.5, 0.5, -3.0, -0.5, 1.5, -2.2][k]), 900, 2), 0.17, 0.01), 3.0)
    return cut(room(lay((body, 0.0, 0.9), (heel(k, -2, 2200, 0.06), 0.0, 0.45), (grains(r, EARTH, [(0.0, 0.016, 30, 1.0), (0.028, 0.045, 34, 0.55)], 350, 6000, (-9, -1), (3, 12), 0.5), 0.002, 0.85)), wet=0.05), 0.24, 0.10)

@snd('dig_break', 5)
def dig_break(r, k):
    body = soft(die(lp(pitch(rec(MUTED[(k + 2) % 4]), [-5.0, -3.5, -6.0, -4.2, -5.5][k]), 700, 2), 0.24, 0.02), 4.0)
    slide = lay((crumbs(r, -7, 2500, 0.34, 14.0), 0.0, 1.0), (crumbs(r, -10, 1900, 0.42, 20.0), 0.07, 0.8), (crumbs(r, -6, 2600, 0.20, 10.0), 0.16, 0.4))
    return cut(room(lay(body, (grains(r, EARTH, [(0.0, 0.020, 36, 1.0), (0.05, 0.085, 70, 0.7)], 350, 6000, (-9, -1), (3, 13), 0.55), 0.002, 0.9), (slide, 0.018, 0.25)), wet=0.07), 0.42, 0.2)

@snd('dig_stone', 6)
def dig_stone(r, k):
    s = [0.0, 1.6, -1.4, 0.8, 2.4, -0.7][k]; box = die(lp(pitch(rec(['Cajon_hit1_mp_rr1', 'Cajon_hit1_mp_rr2', 'Cajon_hit1_f_rr2'][k % 3]), s), 1700, 2), 0.09, 0.004)
    tock = die(lp(pitch(rec(['Claves1_Hit_v1_rr1_Mid', 'Claves1_Hit_v2_rr1_Mid'][k % 2]), -13.0 + s), 2400, 2), 0.055)      # a clave far down and closed in the hand: a knock, not a note
    return cut(room(lay(soft(box, 1.6), (soft(tock, 1.2), 0.001, 0.62), (grains(r, EARTH, [(0.0, 0.010, 16, 1.0), (0.03, 0.03, 12, 0.5)], 900, 8000, (-3, 4), (2, 6), 0.5), 0.0, 0.34)), wet=0.08), 0.2, 0.09)

@snd('dig_crack', 4)
def dig_crack(r, k):
    s = [0.0, -1.5, 1.2, -0.8][k]; split = lay(soft(die(lp(pitch(rec('Cajon_hit1_f_rr1'), -3 + s), 1900, 2), 0.13), 1.4), (die(lp(pitch(rec(['slapstick_quiet_rr1', 'slapstick_quiet_rr2'][k % 2]), -12 + s), 2200, 2), 0.08), 0.004, 0.4), (die(pitch(rec(MUTED[k]), -4 + s), 0.22), 0.0, 0.7))
    return cut(room(lay(split, (falling(r, 0.34, 15), 0.03, 0.42), (grains(r, EARTH, [(0.0, 0.016, 30, 1.0), (0.05, 0.09, 50, 0.6)], 700, 8000, (-5, 3), (2, 8), 0.5), 0.0, 0.55), (crumbs(r, -7, 2400, 0.3, 12.0), 0.03, 0.16)), wet=0.09), 0.52, 0.2)

@snd('dig_gem', 4)
def dig_gem(r, k):
    """Essence coming loose: one glass touched, over the stone letting go of it. Not a tune."""
    s = [0.0, 2.0, -3.0, 4.0][k]; a = soft(pitch(rec('glass4_D5_Fast_1_Decay'), s + 4.0), 6.0); b = soft(pitch(rec('glass3_A#4_Fast_1_Decay'), s + 8.18), 6.0); c = soft(pitch(rec('glass1_D#4_Fast_1_Decay'), s + 8.0), 6.0)      # two glasses not quite in tune with one another, so that it shimmers, and a lower one under them
    g = die(lay(a, (b, 0.012, 0.7), (c, 0.0, 0.45)), 0.62, 0.06)
    return cut(room(lay((soft(die(lp(rec('Cajon_hit1_mp_rr2'), 1500), 0.08), 1.5), 0.0, 0.65), (g, 0.016, 0.72), (falling(r, 0.2, 5, 0.03), 0.02, 0.22), (crumbs(r, -6, 2600, 0.16, 6.0), 0.01, 0.16)), wet=0.14, t60=0.3), 0.7, 0.35)

@snd('dig_hollow', 4)
def dig_hollow(r, k):
    """The same blow with a cavern close behind it: the skin of a big drum left free to ring."""
    s = [0.0, -1.5, 1.0, -2.5][k]; boom = soft(die(lp(pitch(rec(['HDrumL_Hit_v2_rr1_Sum', 'HDrumL_Hit_v2_rr2_Sum'][k % 2]), -4 + s), 420, 2), 0.75, 0.05), 5.0)
    return cut(room(lay(boom, (die(lp(rec(MUTED[k]), 900), 0.1), 0.0, 0.45), (crumbs(r, -8, 2200, 0.16, 5.0), 0.014, 0.16)), size=0.03, wet=0.30, t60=0.5, dark=900), 0.72, 0.4)

@snd('cart_roll', 6)
def cart_roll(r, k):
    """An iron cart on rails, two tiles of it: the wheels rolling (a chair's, an octave down), and the two soft knocks as they cross where the rails meet."""
    src = rec(['Chair Roll 1', 'Chair Roll 2'][k % 2]); a = int(SR * (0.5 + 0.35 * k)); roll = lp(pitch(src[a:a + int(SR * 0.42)], -6.0 + r.uniform(-0.6, 0.6)), 3200, 2)[:int(SR * 0.30)]
    n = len(roll); roll = roll * np.minimum(1.0, np.minimum(np.arange(n) / (SR * 0.05), (n - np.arange(n)) / (SR * 0.09)))
    def knock(g): return soft(die(lp(pitch(rec(['wood_click_f_rr1', 'wood_click_f_rr2'][k % 2]), -10.0 + r.uniform(-1, 1)), 2600, 2), 0.05), 1.5) * g
    def tap(g): return soft(die(lp(pitch(rec(['Big Knife - Tap 1', 'Big Knife - Tap 2', 'Big Knife - Tap 3'][k % 3]), -5.0 + r.uniform(-1, 1)), 5200, 2), 0.045), 1.5) * g
    return cut(room(lay((roll, 0.0, 0.8), (knock(1.0), 0.05, 0.55), (tap(1.0), 0.052, 0.16), (knock(1.0), 0.125, 0.42), (tap(1.0), 0.127, 0.12)), wet=0.06), 0.32, 0.08)

@snd('cart_go', 2)
def cart_go(r, k):
    """The brake let off: a hinge that wants oil, and the wheels begin."""
    h = rec('Metal Hinge 1'); a = int(SR * [0.74, 1.66][k]); sq = lp(pitch(h[a:a + int(SR * 0.34)], -4.0), 4200, 2); n = len(sq); sq = sq * np.minimum(1.0, np.minimum(np.arange(n) / (SR * 0.02), (n - np.arange(n)) / (SR * 0.12)))
    ro = lp(pitch(rec('Chair Roll 1')[int(SR * 0.2):int(SR * 0.8)], -7.0), 2600, 2); m = len(ro); ro = ro * np.minimum(1.0, np.minimum(np.arange(m) / (SR * 0.2), (m - np.arange(m)) / (SR * 0.2)))
    return cut(room(lay((soft(die(lp(rec('Cajon_hit1_mp_rr1'), 1500), 0.09), 1.5), 0.0, 0.5), (sq, 0.01, 0.55), (ro, 0.08, 0.7)), wet=0.07), 0.62, 0.2)
