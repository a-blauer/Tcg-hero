"""1.29.2: the thirteen sounds the player did not like when he heard them on the sound board, made again. What he said stands with each. For every one there are three to choose
from (OPT); PICK says which the game has. He chooses on the board; the others stay here in case he changes his mind.
What went wrong the first time: everything had been weighed alike ("no sound may be dull" had made coins thick and a tear deep), what was magic was made of paper and melons, and
good news was tapped out on a hand drum. So: metal is thin, paper is crisp, magic shines, and a level is a fanfare, on the soundtrack's own instruments and out of its own tune."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import *
import kit
from reg import snd
from set_shop import cover, knock, tines, sheet
from set_fight import drum, swell, dust
from set_foes import bend, cat
from set_life import crumbs, EARTH, S6
try: import set_dig                         # (only in the digging game; read first, so that what is here takes the place of what is there)
except ImportError: set_dig = None
kit.FAMILY.update({'chimes': 'sus_*_r01_main', 'glock': 'glock_medium_*', 'glock_soft': 'glock_soft_*', 'concert': 'KSHarp_*_mf1', 'marimba': 'Marimba_hit_Outrigger_*_med_*', 'vibes': 'Vibes_hard_*_v2_*', 'kalimba': kit.FAMILY['thumb'], 'bowed': kit.FAMILY['bowed_vibes']}); kit.TRUE |= {'chimes', 'glock', 'glock_soft', 'concert', 'marimba', 'vibes', 'kalimba', 'bowed'}
PICK = {'cave_in': 'C', 'chest': 'B', 'pickup': 'C', 'burst': 'A', 'ray': 'A', 'blink': 'A', 'coin': 'C', 'pack_tear': 'A', 'confirm': 'C', 'reward': 'A',      # what he chose on the sound board, 2026-12-30 (and the caves: A)
        'c_hurt': 'D',      # sent back once, chosen on 2026-12-31
        'level_up': 'D',      # sent back, chosen on 2026-12-31
        'pour': 'A', 'beat_perfect': 'A', 'work_good': 'A', 'work_great': 'A',      # 2.0.1: and these four
        'checkout': 'B',      # 2.1.2: his pick
        'learn': 'A', 'learn_fine': 'A', 'learn_grand': 'A'}      # 2.1.3: a card learned at the altar: his picks
OPT = {}
def opt(name, letter, says, takes=1):
    def f(fn): OPT.setdefault(name, {})[letter] = (says, fn, takes); return fn
    return f

# ------------------------------------------------------------------ what several are made of
def orch(parts, d, wet=0.18, size=1.3):
    """A bar or two on the instruments of the soundtrack. parts: [(preset, [(key, when, how long, how hard), ...], how loud), ...]."""
    from synthkit import oneshot, reverb
    y = np.zeros(N(d))
    for preset, ns, g in parts: x = oneshot(preset if preset >= 0 else 0, ns, d, drums=preset < 0, tail=0.0); n = min(len(x), len(y)); y[:n] += x[:n] * g
    return reverb(np.stack([y, y], axis=1), wet, size).mean(axis=1)
def back(x): return x[::-1].copy()
def upto(name, end, d, semis=0.0):
    """The last d seconds of a swell, so that it arrives at its loudest at `end`: (sound, when)."""
    x = pitch(raw(name), semis); e = np.convolve(np.square(x), np.ones(N(0.05)) / N(0.05), 'same'); i = int(e.argmax()); USED[name] = max(USED.get(name, 0.0), i / SR + 0.1); y = x[max(0, i - N(d)): i]; y = y / (np.abs(y).max() + 1e-9); y = fade_ends(y * np.linspace(0, 1, len(y)) ** 1.2, 0.02, 0.012); return y, end - len(y) / SR
def jingle(r, semis=0.0, t60=0.10):
    """One small coin on another: a tambourine's brass disc, only the ring of it."""
    nm = pick(r, ['Tamb1_Hit_v2_rr1_Mid', 'Tamb2_Hit_v1_rr1_Mid', 'Tamb2_Hit_v2_rr2_Mid', 'Tamb1_Hit_v1_rr1_Mid']); x = hp(rec(nm, 0.0, 0.5), 2600, 4); return die(pitch(x, semis), t60, 0.002)
def ring(r, semis, t60=0.18):
    """The note a small coin has: a triangle and a finger cymbal, stopped soon."""
    return lay((die(hp(pitch(rec('Fing_Cymb'), semis), 2200), t60), 0.0, 1.0), (die(hp(pitch(rec('Triangle1_Hit_v1_rr1_Mid'), semis + 5), 3000), t60 * 0.8), 0.001, 0.5))
def stars(r, d, n, keys, fam='glock_soft', t60=0.5, first=0.0):
    """Points of light: single high notes, thinning out."""
    return place(*[(note(fam, pick(r, keys), t60 * 1.4, t60), first + d * r.random() ** 1.5, r.uniform(0.25, 1.0)) for _ in range(n)])
def dense(x, drive=2.5):
    """Rounds off the few sharpest edges, so that the body of a sound can be heard and not only its loudest crack."""
    x = x / (np.abs(x).max() + 1e-9); return np.tanh(x * drive) / np.tanh(drive)
PENTA = [84, 86, 88, 91, 93, 96, 98, 100]

# ------------------------------------------------------------------ "A wall falls in"
@opt('cave_in', 'A', 'It cracks, then rocks tumble', 2)
def cave_a(r, k):
    s = [0, -2][k]; L = [(pitch(rec('bfh1_rock_breaking_01'), -5 + s), 0.0, 1.0), (drum('BDrumNew_hit_v5_rr%d_Sum' % (1 + k), -3, 0.45, 220), 0.03, 0.75)]
    for nm, t, p, g in [('bfh1_rock_falling_01', 0.12, -8, 0.9), ('bfh1_rock_falling_03', 0.30, -5, 0.85), ('bfh1_rock_falling_08', 0.50, -7, 0.65), ('stones_03', 0.62, -4, 0.5), ('bfh1_rock_falling_06', 0.98, -2, 0.28), ('sfx100v2_stones_02', 1.16, 0, 0.2)]: L.append((pitch(rec(nm), p + s), t + r.uniform(-0.02, 0.02), g))
    return cut(room(lay((dense(lay(*L), 5.0), 0.0, 0.8), (drum('BDrumNew_hit_v5_rr2_Sum', -6, 0.5, 200), 0.32, 0.5), (swell(lp(hp(bit('rain', 1.0 + k, 1.6), 400), 1400), 0.3, 1.5), 0.1, 0.12)), 0.03, 0.18, 0.6, 5, 3000), 1.9, 0.6)
@opt('cave_in', 'B', 'Big boulders, deep and slow', 2)
def cave_b(r, k):
    L = [(drum('BDrumNew_hit_v7_rr%d_Sum' % (1 + k), -4, 0.7, 260), 0.0, 1.0)]
    for t, g in [(0.0, 1.0), (0.22, 0.9), (0.47, 0.8), (0.80, 0.55), (1.15, 0.3)]: L += [(pitch(rec(pick(r, ['bfh1_rock_falling_01', 'bfh1_rock_falling_02', 'bfh1_rock_breaking_01'])), r.uniform(-15, -11)), t, g), (drum('BDrumNew_hit_v5_rr1_Sum', r.uniform(-7, -3), 0.4, 200), t + 0.02, g * 0.55)]
    return cut(room(lay(*L, (pitch(rec('stones_02'), -6), 0.9, 0.25)), 0.03, 0.2, 0.8, 5, 2200), 2.1, 0.7)
@opt('cave_in', 'C', 'Earth and gravel pouring down', 2)
def cave_c(r, k):
    return cut(room(lay((pitch(rec('bfh1_breaking_0%d' % (2 + k)), -7), 0.0, 0.8), (crumbs(r, EARTH, [(0.0, 0.05, 60, 1.0), (0.12, 0.26, 260, 0.8), (0.5, 0.35, 160, 0.4)], 250, 7000, (-10, -1), (4, 16), 0.6), 0.0, 1.0), (pitch(rec('stones_01'), -5), 0.18, 0.5), (pitch(rec('sfx100v2_stones_03'), -3), 0.55, 0.3), (drum('BDrumNew_hit_v5_rr1_Sum', -4, 0.4, 220), 0.02, 0.6)), 0.03, 0.14, 0.5, 5, 3000), 1.7, 0.6)

# ------------------------------------------------------------------ "Opening a chest"
@opt('chest', 'A', 'Latch, lid, and a glow', 2)
def chest_a(r, k):
    s = [0, 2][k]; latch = rec('lock_open_01', 0.42, 0.74, False); lid = lay((pitch(rec('wood_close_02'), 3), 0.0, 1.0), (pitch(rec('wood_slam_02'), 2), 0.0, 0.5)); shine = place(*[(note('concert', m + s, 1.4, 1.2), i * 0.075, 0.9) for i, m in enumerate([64, 67, 72, 76])])
    return cut(room(lay((die(latch, 0.25), 0.0, 0.42), (swell(lp(hp(bit('Gentle Swish', 0.02, 0.24), 500), 3000), 0.1, 0.22), 0.14, 0.16), (lid, 0.30, 0.75), (shine, 0.42, 0.95), (stars(r, 0.5, 5, [m + s for m in PENTA]), 0.62, 0.20)), 0.02, 0.16, 0.6, 5, 4200), 1.7, 0.7)
@opt('chest', 'B', 'Just the chest: two latches and the lid', 2)
def chest_b(r, k): return cut(room(lay((die(rec('lock_02'), 0.12), 0.0, 0.8), (die(pitch(rec('lock_02'), 2), 0.12), 0.13, 0.9), (die(rec('lock_open_01', 0.42, 0.74, False), 0.2), 0.27, 0.5), (pitch(rec('wood_slam_0%d' % (2 + k)), 1), 0.46, 1.0), (pitch(rec('wood_close_02'), -1), 0.47, 0.7)), 0.02, 0.12, 0.25, 5, 3600), 0.95, 0.3)
@opt('chest', 'C', 'A lid and a shower of gold', 2)
def chest_c(r, k):
    fall = place(*[(jingle(r, r.uniform(-8, -1), r.uniform(0.08, 0.2)), 0.55 * r.random() ** 1.3, r.uniform(0.25, 1.0)) for _ in range(22)])
    return cut(room(lay((die(rec('lock_open_01', 0.42, 0.74, False), 0.2), 0.0, 0.5), (pitch(rec('wood_close_02'), 2), 0.20, 1.0), (fall, 0.30, 0.42), (place(*[(note('concert', m, 1.4, 1.1), i * 0.02, 0.9) for i, m in enumerate([60, 67, 72, 76])]), 0.34, 0.8)), 0.02, 0.15, 0.5, 5, 5000), 1.5, 0.6)

# ------------------------------------------------------------------ "Picking something up": heard hundreds of times a day, several at once
@opt('pickup', 'A', 'A quick pluck, never the same note twice', 5)
def pick_a(r, k): return cut(lay((die(note('kalimba', [72, 76, 79, 74, 81][k], 0.3), 0.14, 0.01), 0.0, 1.0), (die(note('marimba', [84, 88, 91, 86, 93][k], 0.2), 0.05), 0.0, 0.4), (die(hp(rec('Cap Click 1'), 1500), 0.02), 0.0, 0.18)), 0.16, 0.08)
@opt('pickup', 'B', 'A light pop, no note', 4)
def pick_b(r, k): return cut(lay((die(hp(pitch(rec(['Bottle Pop 1', 'Bottle Pop 2'][k % 2]), 9 + S6[k]), 500), 0.035), 0.0, 1.0), (hp(sheet('Paper Flutter 3', [0.0, 0.08, 0.60, 0.68][k], 0.08, 9000, 0.004, 0.05), 1500), 0.008, 0.45)), 0.12, 0.05)
@opt('pickup', 'C', 'Into a cloth pouch, with a clink', 4)
def pick_c(r, k): return cut(lay((swell(hp(pitch(bit('Scratchy Fabric %d' % (1 + k % 3), 0.1 + 0.1 * k, 0.16), 2), 700), 0.03, 0.12), 0.0, 0.7), (ring(r, [0, 2, -2, 4][k], 0.09), 0.045, 0.5)), 0.17, 0.07)

# ------------------------------------------------------------------ "Magic bursts (sound kind of wet?)"
@opt('burst', 'A', 'It gathers, then breaks into crystal light', 3)
def burst_a(r, k):
    s = [0, 2, -3][k]; up, at = upto('susCymb1_cresc_1.5s', 0.05, 0.05, 3); hit = place(*[(die(note('chimes', m + s, 1.6), 1.0, 0.05), i * 0.004, 1.0) for i, m in enumerate([60, 67, 72, 76, 84])])
    return cut(room(lay((up, at, 0.5), (hit, 0.045, 1.0), (drum('BDrumNew_hit_v5_rr%d_Sum' % (1 + k % 2), 0, 0.3, 260), 0.045, 0.75), (die(hp(rec(['BellTree_Hit_C5_rr1_Mid', 'BellTree_Hit_D5_rr1_Mid', 'BellTree_Hit_A#5_rr1_Mid'][k]), 1500), 0.6), 0.045, 0.32), (stars(r, 0.45, 9, [m + s for m in PENTA], 'glock_soft', 0.35), 0.07, 0.34)), 0.03, 0.2, 0.7, 5, 5000), 1.2, 0.6)
@opt('burst', 'B', 'A deep blast of air with a shimmer after it', 3)
def burst_b(r, k):
    s = [0, 2, -2][k]; w = lp(hp(pitch(rec(['Swish 3', 'Swish 6', 'Swish 2'][k]), -5), 150), 3000); return cut(room(lay((w, 0.0, 0.8), (die(lp(pitch(rec('gong_mf'), 2 + s), 900), 0.6), 0.05, 0.9), (drum('BDrumNew_hit_v7_rr1_Sum', 0, 0.35, 240), 0.05, 0.8), (die(hp(pitch(bit('windchimes_fastAsc1', 0.35, 0.9, 0.01, 0.3), -5 + s), 1500), 0.8, 0.1), 0.08, 0.30)), 0.03, 0.2, 0.7, 5, 4200), 1.15, 0.6)
@opt('burst', 'C', 'Sparks flying out', 3)
def burst_c(r, k):
    s = [0, 2, 4][k]; fizz = swell(hp(bit('rain', 0.5 + k, 0.7), 2500), 0.02, 0.6, 1.0); return cut(room(lay((stars(r, 0.40, 20, [m + s - 12 for m in PENTA] + [m + s for m in PENTA], 'glock', 0.22), 0.0, 1.0), (die(note('vibes', 69 + s, 1.0), 0.5), 0.0, 0.6), (die(note('vibes', 76 + s, 1.0), 0.5), 0.01, 0.6), (fizz, 0.0, 0.16), (drum('HDrumL_Hit_v2_rr1_Sum', 2, 0.25, 400), 0.0, 0.5)), 0.03, 0.18, 0.5, 5, 5000), 0.95, 0.5)

# ------------------------------------------------------------------ "Beam (sounds too harsh)"
def wave(x, hz, deep): t = np.arange(len(x)) / SR; return x * (1 - deep * (0.5 + 0.5 * np.sin(2 * np.pi * hz * t)))
@opt('ray', 'A', 'A warm, steady hum', 3)
def ray_a(r, k):
    s = [0, 2, -2][k]; d = 1.05; return cut(room(lay((swell(note('cello', 48 + s, d + 0.2), 0.06, d, 0.7), 0.0, 1.0), (swell(note('cello', 55 + s, d + 0.2), 0.08, d, 0.7), 0.0, 0.7), (wave(swell(note('chimes', 72 + s, d + 0.2), 0.05, d, 0.7), 9, 0.4), 0.0, 1.0), (wave(swell(note('bowed', 79 + s, d + 0.2), 0.1, d, 0.7), 7, 0.4), 0.0, 0.5), (swell(under(hp(bit('wind', 3 + 2 * k, d + 0.1), 600), 2600), 0.08, d, 0.8), 0.0, 0.25)), 0.03, 0.16, 0.5, 5, 2200), 1.2, 0.35)
@opt('ray', 'B', 'Voices, holy and bright', 3)
def ray_b(r, k):
    s = [0, 2, -2][k]; d = 1.1; v = orch([(52, [(60 + s, 0, 0.9, 100), (67 + s, 0, 0.9, 100), (72 + s, 0, 0.9, 96)], 1.0), (48, [(48 + s, 0, 0.9, 80), (55 + s, 0, 0.9, 76)], 0.6)], d + 0.3, 0.2, 0.9); return cut(lay((swell(v, 0.05, d + 0.2, 0.6), 0.0, 1.0), (die(note('chimes', 84 + s, 1.0), 0.7), 0.0, 0.3)), 1.25, 0.4)
@opt('ray', 'C', 'Glass and air', 3)
def ray_c(r, k):
    s = [0, 2, -3][k]; d = 1.0; return cut(room(lay((wave(swell(note('bowed', 69 + s, d + 0.2), 0.05, d, 0.7), 12, 0.3), 0.0, 1.0), (swell(note('bowed', 57 + s, d + 0.2), 0.05, d, 0.7), 0.0, 0.8), (swell(under(hp(bit('wind', 3 + 2 * k, d + 0.1), 250), 1800), 0.08, d, 0.8), 0.0, 0.5)), 0.03, 0.16, 0.5, 5, 2200), 1.15, 0.35)

# ------------------------------------------------------------------ "Blink (doesn't sound like magic)"
@opt('blink', 'A', 'Light folds in, and you step out of it', 3)
def blink_a(r, k):
    s = [0, 2, -2][k]; inn = back(die(hp(bit('windchimes_fastAsc1', 0.36, 0.5, 0.002, 0.1), 1200), 0.45, 0.02)); inn = inn[-N(0.08):] * np.linspace(0, 1, N(0.08))
    return cut(room(lay((inn, 0.0, 0.7), (swell(lp(hp(pitch(rec('Swish 1'), 5), 500), 6000), 0.06, 0.16), 0.0, 0.6), (die(note('chimes', 79 + s, 1.2), 0.8), 0.075, 0.8), (die(note('chimes', 86 + s, 1.2), 0.7), 0.095, 0.6), (stars(r, 0.40, 8, [m + s for m in PENTA], 'glock_soft', 0.3), 0.12, 0.5)), 0.03, 0.2, 0.6, 5, 5200), 1.05, 0.55)
@opt('blink', 'B', 'A sweep up a harp', 3)
def blink_b(r, k):
    s = [0, 2, 4][k]; run = place(*[(note('concert', m + s, 0.9, 0.7), i * 0.018, 0.5 + 0.06 * i) for i, m in enumerate([67, 69, 72, 74, 76, 79, 81, 84, 86, 88])]); return cut(room(lay((run, 0.0, 1.0), (swell(lp(hp(pitch(rec('Classic Swish 3'), 2), 500), 5000), 0.1, 0.24), 0.0, 0.35), (die(note('chimes', 91 + s, 1.0), 0.6), 0.19, 0.4)), 0.03, 0.18, 0.6, 5, 5000), 1.0, 0.5)
@opt('blink', 'C', 'A bend and a puff', 3)
def blink_c(r, k):
    s = [0, 2, -2][k]; up = bend(note('bowed', 69 + s, 0.5), -6, 17)[:N(0.15)]; return cut(room(lay((fade_ends(up, 0.02, 0.03), 0.0, 0.7), (die(lp(hp(pitch(rec('Swish 4'), 3), 400), 6000), 0.2), 0.07, 0.8), (die(hp(rec('Triangle1_Hit_v1_rr1_Mid'), 2000), 0.35), 0.13, 0.35), (die(note('chimes', 84 + s, 0.8), 0.4), 0.13, 0.6)), 0.02, 0.18, 0.45, 5, 5000), 0.8, 0.4)

# ------------------------------------------------------------------ "Creature is hit (sounds too clicky)"
@opt('c_hurt', 'A', 'A soft thump', 5)
def hurt_a(r, k): return cut(soft(lay((drum(['HDrumL_HitMuted_v3_rr1_Sum', 'HDrumL_HitMuted_v3_rr2_Sum', 'HDrumS_HitMuted_v2_rr1_Sum', 'HDrumS_HitMuted_v2_rr2_Sum', 'HDrumL_HitMuted_v2_rr1_Sum'][k], 2 + S6[k], 0.12, 420), 0.0, 1.0), (die(lp(pitch(rec('Knock the Melon %d' % (1 + k % 3)), -3 + S6[k]), 420), 0.1), 0.0, 0.7), (swell(lp(bit('Scratchy Fabric 1', 0.1 * k, 0.12), 900), 0.02, 0.1), 0.004, 0.25)), 5.0), 0.17, 0.07)
@opt('c_hurt', 'B', 'A slap on thick fur', 5)
def hurt_b(r, k): return cut(soft(lay((die(lp(pitch(rec('Slap the Melon %d' % (1 + k % 3)), -5 + S6[k]), 700), 0.10), 0.0, 1.0), (drum('HDrumL_HitMuted_v2_rr1_Sum', S6[k], 0.1, 300), 0.0, 0.8), (swell(lp(hp(bit('Scratchy Fabric 2', 0.12 * k, 0.12), 300), 1300), 0.02, 0.1), 0.004, 0.5)), 3.5), 0.16, 0.07)
@opt('c_hurt', 'C', 'A thump and a grunt', 5)
def hurt_c(r, k): return cut(lay((hurt_a(r, k), 0.0, 1.0), (fade_ends(cat([14, 17, 15, 14, 17][k], [0.4, 0.5, 0.9, 0.7, 0.3][k], 0.13, -9 + S6[k], 900), 0.012, 0.05), 0.012, 0.45)), 0.2, 0.08)

# ------------------------------------------------------------------ "Coins (sounds too heavy and thick)"
@opt('coin', 'A', 'A few small coins, thin and bright', 4)
def coin_a(r, k):
    n = [3, 2, 4, 3][k]; t = 0.0; L = []
    for i in range(n): L += [(ring(r, r.uniform(-7, -2), 0.12), t, 1.0 - 0.12 * i), (jingle(r, r.uniform(-7, -3), 0.06), t, 0.55)]; t += r.uniform(0.05, 0.08)
    return cut(lay(*L), 0.40, 0.18)
@opt('coin', 'B', 'A handful poured out', 4)
def coin_b(r, k):
    x = hp(pitch(rec('item_coins_0%d' % (1 + k)), [2, 1, 3, 2][k]), 1400, 3); e = np.abs(x); i = int(np.argmax(e > e.max() * 0.2)); return cut(dense(x[max(0, i - N(0.004)):], 1.6), 0.46, 0.2)
@opt('coin', 'C', 'One coin flicked and caught', 4)
def coin_c(r, k): s = [0, 2, -2, 3][k]; return cut(lay((ring(r, -5 + s, 0.34), 0.0, 1.0), (ring(r, 0 + s, 0.22), 0.075, 0.55)), 0.44, 0.24)

# ------------------------------------------------------------------ "Opening a pack (sounds too deep)"
def foil(r, t, d, p=2): return hp(pitch(bit(pick(r, ['Crinkle Plastic 11', 'Crinkle Plastic 8']), t, d * 2 ** (p / 12.0), 0.004, 0.05), p), 1800, 4)
@opt('pack_tear', 'A', 'Foil torn along the top, cards slid out', 3)
def pack_a(r, k):
    rip = hp(pitch(rec('Rip and Tear 2', 0.80, 1.20, False), 6 + k), 1600, 4); slide = swell(hp(pitch(rec(['Gentle Swish', 'Classic Swish 3', 'Classic Swish 1'][k]), 4), 1500), 0.05, 0.18)
    return cut(lay((dense(lay((foil(r, 0.2 + 0.4 * k, 0.12), 0.0, 0.5), (rip, 0.07, 1.0), (foil(r, 0.9 + 0.3 * k, 0.26), 0.09, 0.5)), 3.0), 0.0, 0.8), (slide, 0.38, 0.5)), 0.62, 0.12)
@opt('pack_tear', 'B', 'One quick rip', 3)
def pack_b(r, k): return cut(dense(lay((hp(pitch(rec('Rip and Tear 2', 0.80, 1.22, False), 9 + k), 2000, 4), 0.0, 1.0), (foil(r, 1.2 + 0.3 * k, 0.22), 0.01, 0.6)), 3.0), 0.32, 0.08)
@opt('pack_tear', 'C', 'Foil, then a glint of what is inside', 3)
def pack_c(r, k): return cut(room(lay((pack_a(r, k), 0.0, 1.0), (stars(r, 0.25, 5, PENTA, 'glock_soft', 0.35), 0.40, 0.45), (die(note('chimes', 84, 0.8), 0.5), 0.42, 0.25)), 0.02, 0.12, 0.4, 5, 5200), 0.95, 0.4)

# ------------------------------------------------------------------ "Confirmed (not satisfying/too deep)"
@opt('confirm', 'A', 'Two notes going up, with a click', 3)
def conf_a(r, k):
    s = [0, 0, 2][k]; return cut(room(lay((die(hp(rec('Click Button 1'), 900), 0.03), 0.0, 0.35), (die(note('kalimba', 79 + s, 0.6), 0.35), 0.0, 0.85), (die(note('kalimba', 84 + s, 0.7), 0.5), 0.075, 1.0), (die(note('glock_soft', 96 + s, 0.5), 0.3), 0.075, 0.22)), 0.015, 0.1, 0.25, 5, 5000), 0.5, 0.25)
@opt('confirm', 'B', 'A crisp stamp and one clear bell', 3)
def conf_b(r, k):
    s = [0, 2, -2][k]; return cut(room(lay((die(hp(rec('Good Thunk'), 500), 0.05), 0.0, 0.7), (die(hp(rec('Gentle Clicks 1'), 1500), 0.03), 0.0, 0.4), (die(note('chimes', 84 + s, 0.9), 0.5), 0.02, 0.9)), 0.015, 0.1, 0.3, 5, 5000), 0.5, 0.28)
@opt('confirm', 'C', 'Wooden: tk-tok', 3)
def conf_c(r, k):
    s = [0, 2, -2][k]; return cut(room(lay((die(note('marimba', 79 + s, 0.4), 0.12), 0.0, 0.8), (die(note('marimba', 84 + s, 0.4), 0.20), 0.07, 1.0), (die(hp(rec('wood_click_mp'), 1200), 0.02), 0.07, 0.25)), 0.012, 0.08, 0.2, 5, 4500), 0.34, 0.15)

# ------------------------------------------------------------------ "Reward (just bad overall)": the first three notes of the soundtrack's own tune (mi, sol, do), in good spirits
@opt('reward', 'A', 'Harp and bells', 2)
def rew_a(r, k):
    s = [0, 2][k]; harp = place(*[(note('concert', m + s, 1.8, 1.5), t, g) for m, t, g in [(64, 0.0, 0.8), (67, 0.10, 0.85), (72, 0.20, 1.0), (76, 0.33, 0.9), (48, 0.20, 0.7), (55, 0.21, 0.6)]]); st = orch([(48, [(60 + s, 0.18, 0.55, 70), (64 + s, 0.18, 0.55, 70), (67 + s, 0.18, 0.55, 70)], 1.0)], 1.4, 0.2, 1.0)
    return cut(room(lay((harp, 0.0, 1.0), (place((note('glock_soft', 84 + s, 1.0, 0.8), 0.20, 1.0), (note('glock_soft', 88 + s, 1.0, 0.8), 0.33, 0.9)), 0.0, 0.40), (st, 0.0, 0.34)), 0.03, 0.12, 0.6, 5, 5000), 1.5, 0.7)
@opt('reward', 'B', 'Flute and plucked strings', 2)
def rew_b(r, k):
    s = [0, 2][k]; return cut(orch([(73, [(76 + s, 0.0, 0.10, 96), (79 + s, 0.11, 0.10, 100), (84 + s, 0.22, 0.42, 108)], 1.0), (45, [(48 + s, 0.0, 0.2, 100), (60 + s, 0.0, 0.2, 90), (64 + s, 0.11, 0.2, 90), (48 + s, 0.22, 0.3, 104), (55 + s, 0.22, 0.3, 96), (67 + s, 0.22, 0.3, 96)], 1.2), (9, [(96 + s, 0.22, 0.4, 70)], 0.4)], 1.3, 0.2, 1.1), 1.2, 0.5)
@opt('reward', 'C', 'A music box and a few coins', 2)
def rew_c(r, k):
    s = [0, 2][k]; mb = orch([(10, [(76 + s, 0.0, 0.5, 100), (79 + s, 0.11, 0.5, 100), (84 + s, 0.22, 0.8, 110), (88 + s, 0.36, 0.8, 96)], 1.0), (8, [(72 + s, 0.22, 0.8, 80), (64 + s, 0.22, 0.8, 70)], 0.7)], 1.4, 0.16, 0.9); return cut(lay((mb, 0.0, 1.0), (coin_b(r, k), 0.22, 0.22)), 1.3, 0.55)

# ------------------------------------------------------------------ "Level up (doesn't feel triumphant or exciting)"
def crash(at, d=2.0): return (die(rec('susCymb1_hit_f1', 0.0, d + 0.3), d, 0.1), at)
@opt('level_up', 'A', 'A brass fanfare on the game\'s own tune', 1)
def lvl_a(r, k):
    a, b, c, e = 0.17, 0.34, 0.80, 0.99; tr = [(76, 0.0, 0.14, 112), (79, a, 0.14, 114), (84, b, 0.40, 120), (86, c, 0.16, 118), (88, e, 1.25, 124)]
    hold = lambda L, t, d, v: [(m, t, d, v) for m in L]
    P = [(56, tr + [(m - 12, t, d, v - 10) for m, t, d, v in tr[:2]] + [(72, b, 0.4, 104), (74, c, 0.16, 104), (79, e, 1.25, 110)], 1.0),
         (60, hold([60, 64, 67], 0.0, 0.14, 100) + hold([60, 64, 67], a, 0.14, 100) + hold([60, 65, 69], b, 0.42, 108) + hold([59, 62, 67], c, 0.17, 108) + hold([60, 64, 67, 72], e, 1.3, 116), 0.9),
         (57, hold([48], 0.0, 0.14, 104) + hold([48], a, 0.14, 104) + hold([41, 53], b, 0.42, 110) + hold([43, 55], c, 0.17, 110) + hold([36, 48, 55], e, 1.3, 118), 0.9),
         (48, hold([72, 76, 79, 84], e, 1.35, 104), 0.7), (47, [(48, 0.0, 0.3, 112), (41, b, 0.4, 112)] + [(43, c + 0.032 * i, 0.05, 84 + 6 * i) for i in range(6)] + [(36, e, 1.0, 126)], 1.1), (9, [(100, e, 0.8, 84), (96, b, 0.4, 70)], 0.5)]
    up, at = upto('susCymb1_cresc_1.5s', e, 0.6); gl = upto('Gliss_Up_Med_ff_1', e, 0.5)
    return cut(lay((orch(P, 2.9, 0.2, 1.6), 0.0, 1.0), (up, at, 0.16), (crash(e)[0], e, 0.22), (gl[0], gl[1], 0.22)), 2.7, 1.0)
@opt('level_up', 'B', 'A rush upward into one huge chord', 1)
def lvl_b(r, k):
    run = [60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79, 81, 83]; st = 0.036; e = st * len(run) + 0.02; hold = lambda L, d, v: [(m, e, d, v) for m in L]
    P = [(48, [(m, i * st, st * 1.1, 84 + 3 * i) for i, m in enumerate(run)] + hold([48, 55, 60, 64, 67, 72, 76, 84], 1.5, 120), 1.0), (73, [(m + 12, i * st, st * 1.1, 80 + 3 * i) for i, m in enumerate(run)] + hold([96], 0.5, 104), 0.5), (56, hold([72, 76, 79], 1.4, 118), 0.8), (60, hold([60, 64, 67], 1.4, 118), 0.8), (57, hold([36, 48, 55], 1.4, 118), 0.8),
         (52, hold([60, 67, 72, 76], 1.5, 112), 0.8), (14, hold([72, 79], 1.5, 110), 0.7), (47, [(36, e, 1.0, 127), (43, e + 0.62, 0.4, 96), (36, e + 0.78, 0.9, 118)], 1.2), (56, [(79, e + 0.62, 0.13, 110), (84, e + 0.78, 0.8, 122)], 0.8)]
    up, at = upto('susCymb1_cresc_1.5s', e, 0.5); return cut(lay((orch(P, 2.7, 0.22, 1.7), 0.0, 1.0), (up, at, 0.22), (crash(e)[0], e, 0.3)), 2.6, 1.0)
@opt('level_up', 'C', 'Drums and horns, like a village cheering', 1)
def lvl_c(r, k):
    H = [0.0, 0.18, 0.36, 0.45, 0.54, 0.90]; e = 0.90; b = place(*[(drum('BDrumNew_hit_v7_rr%d_Sum' % (1 + i % 2), 0, 0.5, 700), t, g) for i, (t, g) in enumerate(zip(H, [1.0, 0.8, 0.9, 0.6, 0.9, 1.1]))]); hold = lambda L, t, d, v: [(m, t, d, v) for m in L]
    P = [(60, hold([55, 60], 0.0, 0.16, 110) + hold([55, 60], 0.18, 0.16, 110) + hold([60, 64], 0.36, 0.5, 114) + hold([60, 64, 67, 72], e, 1.2, 122), 1.0), (61, hold([64, 72], 0.36, 0.17, 104) + hold([67, 74], 0.54, 0.34, 108) + hold([72, 76, 79], e, 1.1, 118), 0.7), (57, hold([48], 0.0, 0.16, 108) + hold([48], 0.18, 0.16, 104) + hold([41], 0.36, 0.5, 110) + hold([36, 48], e, 1.2, 118), 0.8),
         (9, [(88, 0.36, 0.3, 92), (91, 0.54, 0.3, 94), (96, e, 0.9, 104)], 0.7), (45, hold([48, 60, 64, 67], e, 0.4, 110), 0.8)]
    claps = place(*[(rec('Tamb1_Hit_v1_rr1_Mid', 0, 0.3), t, g) for t, g in [(0.18, 0.5), (0.54, 0.6), (e, 1.0), (e + 0.18, 0.4), (e + 0.36, 0.5)]])
    return cut(lay((orch(P, 2.5, 0.18, 1.4), 0.0, 1.0), (b, 0.0, 0.8), (claps, 0.0, 0.14), (crash(e)[0], e, 0.2)), 2.4, 0.9)

# ------------------------------------------------------------------ 2.0.0: two he sent back when he had heard all three of each. D, E and F are to choose from now
# "Creature is hit": the first was "too clicky", A to C "too muffled" (nothing at all in them over 2 kHz). So neither a click nor a cushion: the whole of a smack. Its crack lasts (30 ms, 1 to 6 kHz),
# there is flesh under it, and only a little weight.
SMACK = [6, 12, 20, 27, 24, 10, 1.0]                                       # (what he picked among the others is as bright: gravel, a chest's latches)
def from_peak(x, before=0.003):
    """A recording from just before its loudest moment on."""
    e = np.convolve(np.abs(x), np.ones(N(0.002)) / N(0.002), 'same'); return x[max(0, int(e.argmax()) - N(before)):]
def hide(r, k, d, t60, semis=0.0):
    """Leather and coarse cloth thrown about by the blow: what is left in the ear after the crack."""
    return die(hp(pitch(bit('Course Fabric %d' % (1 + (k * 2) % 5), 0.15 + 0.22 * k, d * 2 ** (semis / 12.0) + 0.03, 0.001, 0.03), semis), 500), t60, 0.012)
def smack(r, k, s, hands=0.9, wet=1.0, weight=0.6, after=0.6):
    """A flat hand on a thick hide: many small cracks close together instead of one, and what gives under them."""
    a = die(hp(pitch(from_peak(rec('Clap_rr%d' % (1 + k))), -5 + s), 450), 0.20, 0.012); b = die(hp(pitch(rec('Slap the Melon %d' % (1 + k % 3)), -3 + s), 130), 0.24, 0.008); c = die(pitch(from_peak(rec('Cajon_hit1_fff_rr%d' % (1 + k % 2))), -2 + s), 0.20, 0.008)
    return dense(lay((a, 0.0, hands), (b, 0.0, wet), (c, 0.0, weight), (hide(r, k, 0.13, 0.20), 0.002, after)), 4.0)
@opt('c_hurt', 'D', 'A solid smack', 5)
def hurt_d(r, k): return cut(shares(soft(smack(r, k, S6[k]), 1.2), SMACK), 0.17, 0.09)
@opt('c_hurt', 'E', 'A smack with a crunch in it', 5)
def hurt_e(r, k):
    c = die(hp(pitch(rec('bfh1_breaking_02', 0.0, 0.3), -5 + S6[k]), 600), 0.22, 0.016); t = die(hp(bit('Rip and Tear 2', 0.83 + 0.03 * k, 0.14, 0.002, 0.05), 900), 0.18, 0.012)
    return cut(shares(soft(dense(lay((smack(r, k, S6[k] - 1, 0.7, 0.9, 0.7, 0.4), 0.0, 1.0), (c, 0.004, 0.75), (t, 0.006, 0.5)), 3.0), 1.2), [6, 11, 18, 26, 26, 12, 1.0]), 0.19, 0.09)
@opt('c_hurt', 'F', 'A smack and a short cry', 5)
def hurt_f(r, k):
    y = fade_ends(cat([14, 17, 15, 14, 17][k], [0.4, 0.5, 0.9, 0.7, 0.3][k], 0.16, -6 + S6[k], 5000), 0.010, 0.07); return cut(shares(lay((soft(smack(r, k, S6[k], 0.8, 1.0, 0.7), 1.2), 0.0, 1.0), (hp(y, 300), 0.016, 0.62)), [6, 11, 23, 31, 21, 7.5, 0.5]), 0.23, 0.08)

# "Level up": "Too long, too many horn sounds" (they were 2.4 to 2.7 seconds, and A and C were all brass). So: no horn anywhere, everything has happened after a third of a second, and it is over in a little more than one.
def _all(L, t, d, v): return [(m, t, d, v) for m in L]
@opt('level_up', 'D', 'A quick run up the strings and one bright chord', 1)
def lvl_d(r, k):
    e = 0.24; run = list(zip([72, 76, 79, 84, 88], [0.0, 0.05, 0.10, 0.15, 0.195]))
    P = [(45, [(m, t, 0.08, 106 + 4 * i) for i, (m, t) in enumerate(run)] + [(m - 12, t, 0.08, 98 + 4 * i) for i, (m, t) in enumerate(run)], 1.0), (46, [(m, t, 0.5, 100 + 5 * i) for i, (m, t) in enumerate(run)] + _all([60, 67, 72, 76, 84, 91], e, 0.9, 120), 1.0),
         (48, _all([60, 67, 72, 76, 79, 84], e, 0.45, 124), 1.0), (9, [(96, e, 0.6, 108), (100, e + 0.05, 0.6, 98), (103, e + 0.10, 0.6, 98)], 0.45), (47, [(43, 0.0, 0.1, 92), (43, 0.12, 0.1, 100), (36, e, 0.6, 127)], 1.1)]
    return cut(lay((tilt(orch(P, 1.6, 0.16, 0.9), -1.0, 4.0, 200, 2200), 0.0, 1.0), (drum('BDrumNew_hit_v7_rr1_Sum', 0, 0.4, 500), e, 0.4), (crash(e, 0.8)[0], e, 0.18)), 1.2, 0.5)
@opt('level_up', 'E', 'Two knocks, then bells and voices', 1)
def lvl_e(r, k):
    e = 0.27; kn = place((die(pitch(rec('Cajon_hit1_f_rr1'), 2), 0.12, 0.004), 0.0, 0.8), (die(pitch(rec('Cajon_hit1_f_rr2'), 4), 0.12, 0.004), 0.13, 1.0))
    P = [(14, [(72, e, 0.9, 118), (79, e, 0.9, 110)], 0.8), (9, [(84, e, 0.5, 110), (88, e + 0.045, 0.5, 106), (91, e + 0.09, 0.5, 108), (96, e + 0.135, 0.6, 114)], 0.6), (52, _all([60, 64, 67, 72, 76], e, 0.5, 116), 1.0), (48, _all([48, 60, 67, 72], e, 0.45, 104), 0.5), (47, [(36, e, 0.7, 124)], 1.0)]
    return cut(lay((tilt(orch(P, 1.7, 0.18, 1.0), -2.0, 3.5, 200, 2200), 0.0, 1.0), (kn, 0.0, 0.8), (crash(e, 0.7)[0], e, 0.14)), 1.25, 0.55)
@opt('level_up', 'F', 'Three drums going up, and a shout of strings', 1)
def lvl_f(r, k):
    e = 0.30; b = place(*[(die(pitch(rec('TomH_HitM_v2_rr%d_Mid' % (1 + i % 2)), p), 0.22, 0.01), t, g) for i, (t, p, g) in enumerate([(0.0, -5, 0.8), (0.11, -2, 0.9), (0.205, 2, 1.0)])] + [(drum('BDrumNew_hit_v7_rr2_Sum', 0, 0.5, 700), e, 1.2)])
    P = [(48, _all([48, 55, 60, 64, 67, 72, 76, 84], e, 0.40, 127), 1.0), (45, _all([60, 72, 79, 84], e, 0.1, 120), 0.8), (0, _all([36, 48, 60, 67, 72, 76, 84], e, 0.6, 118), 0.8), (9, _all([96, 103], e, 0.5, 106), 0.4)]
    tb = place((rec('Tamb1_Hit_v1_rr1_Mid', 0, 0.3), 0.205, 0.5), (rec('Tamb1_Hit_v1_rr1_Mid', 0, 0.3), e, 1.0))
    return cut(lay((tilt(orch(P, 1.5, 0.16, 0.9), 0.0, 3.5, 200, 2200), 0.0, 1.0), (b, 0.0, 0.8), (tb, 0.0, 0.16), (crash(e, 0.8)[0], e, 0.2)), 1.15, 0.45)

# ------------------------------------------------------------------ 2.0.1: four more he marked: "Pouring sound: sounds too much like scraping or grinding" (it was a tap running: all hiss). "Good
# piece and great piece dont sound positive enough- dont make it too overbearing though". "Perfect step doesnt sound positive enough either" (they were fourths and fifths, which are neither glad nor
# sad). "Relic restored- remove the secondary sound that plays at the end" (set_fight.py). So: liquid is bubbles, not hiss; and good work is told in the key and on the instruments of what he chose
# before (wood, harp and small bells, C major), with the third in it, which is what makes a chord glad.
def glug(r, n, up, t60=0.13):
    """One bubble of air going up into a bottle as something runs out of it."""
    nm, a, d = [('bubble_01', 0.070, 0.20), ('bubble_01', 0.165, 0.16), ('bubble_02', 0.128, 0.20), ('bubble_01', 0.300, 0.18)][n % 4]
    return die(pitch(bit(nm, a, d, 0.003, 0.05), up), t60, 0.012)
def thread(r, k, d, lo=300, hi=1100):
    """What runs under it: running water, only the round part of it."""
    return under(hp(bit('water', [0.5, 2.6, 4.2][k % 3], d, 0.06, 0.2), lo, 3), hi, 3)
@opt('pour', 'A', 'It glugs out of the bottle, higher as the jar fills', 3)
def pour_a(r, k):
    L = []; t = 0.02
    for i in range(9): L.append((glug(r, i * 3 + k, -6 + 1.1 * i + r.uniform(-0.6, 0.6)), t, (0.55 + 0.45 * np.sin(np.pi * (i + 0.8) / 9.6)) * r.uniform(0.85, 1.0))); t += r.uniform(0.080, 0.106)
    return cut(room(lay((place(*L), 0.0, 1.0), (thread(r, k, 0.9, 400, 2200), 0.0, 0.24)), wet=0.06), 1.0, 0.25)
@opt('pour', 'B', 'Four slow glugs, round and deep', 3)
def pour_b(r, k):
    L = []; t = 0.02
    for i in range(4): L += [(glug(r, 2, -9 + 2.4 * i + r.uniform(-0.5, 0.5), 0.20), t, 1.0 - 0.1 * i), (glug(r, i + k, -3 + 2.2 * i, 0.10), t + 0.07, 0.45)]; t += r.uniform(0.185, 0.215)
    return cut(room(lay((place(*L), 0.0, 1.0), (thread(r, k, 0.8, 200, 700), 0.0, 0.16)), wet=0.07), 0.95, 0.22)
@opt('pour', 'C', 'A thin quick stream of drops into a cup', 3)
def pour_c(r, k):
    L = [(glug(r, int(r.integers(4)), 4 + 9.0 * t + r.uniform(-3, 3), 0.055), 0.02 + t * 0.8, r.uniform(0.4, 1.0)) for t in np.sort(r.random(26))]
    return cut(room(lay((place(*L), 0.0, 1.0), (thread(r, k, 0.85, 500, 1900), 0.0, 0.26)), wet=0.08), 0.95, 0.22)

@opt('beat_perfect', 'A', 'Wood and a small bell: tk-ting', 3)
def perf_a(r, k):
    return cut(room(lay((die(note('marimba', 79, 0.4), 0.10), 0.0, 0.62), (die(note('marimba', 84, 0.5), 0.26), 0.065, 1.0), (die(note('glock_soft', 88, 0.8), 0.55), 0.066, 0.50), (die(note('glock_soft', 91, 0.8), 0.5), 0.068, 0.30 + 0.06 * k)), 0.012, 0.10, 0.3, 5, 5200), 0.55, 0.28)
@opt('beat_perfect', 'B', 'Two strings of a harp, close and bright', 3)
def perf_b(r, k):
    return cut(room(lay((die(note('concert', 72, 0.7), 0.35), 0.0, 0.8), (die(note('concert', 76, 0.8), 0.45), 0.055, 1.0), (die(note('glock_soft', 88, 0.7), 0.4), 0.056, 0.24 + 0.05 * k), (die(hp(rec('wood_click_mp'), 1200), 0.02), 0.0, 0.2)), 0.014, 0.12, 0.35, 5, 5000), 0.6, 0.3)
@opt('beat_perfect', 'C', 'One warm chord on wood', 3)
def perf_c(r, k):
    return cut(room(lay((die(note('marimba', 72, 0.6), 0.30), 0.0, 0.9), (die(note('marimba', 76, 0.6), 0.30), 0.008, 0.9), (die(note('marimba', 84, 0.6), 0.26), 0.016, 0.8), (die(note('glock_soft', 96, 0.5), 0.3), 0.018, 0.16 + 0.05 * k)), 0.012, 0.10, 0.25, 5, 4800), 0.5, 0.26)

def harp_chord(keys, gap=0.012, t60=1.0): return place(*[(die(note('concert', m, t60 * 1.5), t60, 0.02), i * gap, 1.0 - 0.06 * i) for i, m in enumerate(keys)])
@opt('work_good', 'A', 'Tk-tah: wood, and a small harp chord', 2)
def good_a(r, k):
    return cut(room(lay((die(note('marimba', 79, 0.4), 0.12), 0.0, 0.55), (harp_chord([60, 67, 72, 76]), 0.12, 1.0), (die(note('marimba', 84, 0.5), 0.24), 0.12, 0.6), (die(note('glock_soft', 88, 0.9), 0.6), 0.125, 0.40 + 0.06 * k), (die(note('glock_soft', 91, 0.9), 0.5), 0.14, 0.22)), 0.016, 0.12, 0.4, 5, 5200), 0.95, 0.45)
@opt('work_good', 'B', 'Three warm notes on wood', 2)
def good_b(r, k):
    return cut(room(lay((die(note('marimba', 72, 0.5), 0.20), 0.0, 0.8), (die(note('marimba', 76, 0.5), 0.20), 0.10, 0.85), (die(note('marimba', 79, 0.6), 0.34), 0.20, 1.0), (die(note('marimba', 72, 0.6), 0.34), 0.202, 0.7), (die(note('glock_soft', 91, 0.8), 0.5), 0.205, 0.16 + 0.05 * k)), 0.014, 0.10, 0.3, 5, 4800), 0.75, 0.32)
@opt('work_good', 'C', 'A thumb piano: two together, then a third', 2)
def good_c(r, k):
    return cut(room(lay((note('kalimba', 72, 0.9, 0.6), 0.0, 0.8), (note('kalimba', 76, 0.9, 0.6), 0.006, 0.8), (note('kalimba', 79, 1.0, 0.8), 0.14, 1.0), (die(note('concert', 60, 1.0), 0.8), 0.14, 0.5), (die(note('glock_soft', 88, 0.7), 0.4), 0.142, 0.12 + 0.05 * k)), 0.016, 0.12, 0.35, 5, 5000), 0.9, 0.4)

@opt('work_great', 'A', 'Tk-tk-tah: the same, with everybody in it', 2)
def great_a(r, k):
    e = 0.20; L = [(die(note('marimba', 79, 0.4), 0.10), 0.0, 0.5), (die(note('marimba', 79, 0.4), 0.10), 0.10, 0.6), (harp_chord([48, 55, 60, 64, 67, 72, 76, 84], 0.014, 1.4), e, 1.0), (die(note('marimba', 84, 0.6), 0.3), e, 0.55), (die(note('marimba', 88, 0.6), 0.3), e + 0.01, 0.45)]
    L += [(die(note('glock_soft', 91, 1.1), 0.9), e + 0.004, 0.46), (die(note('glock_soft', 96, 1.1), 0.9), e + 0.12, 0.38 + 0.05 * k), (die(rec('Tamb1_Hit_v1_rr1_Mid', 0, 0.3), 0.16), e, 0.10), (drum('HDrumL_Hit_v2_rr%d_Sum' % (1 + k), 0, 0.4, 500), e, 0.30)]
    return cut(room(lay(*L), 0.024, 0.14, 0.6, 5, 5200), 1.45, 0.7)
@opt('work_great', 'B', 'Harp and plucked strings: a little hurrah', 2)
def great_b(r, k):
    e = 0.21; st = orch([(45, [(67, 0.0, 0.08, 100), (67, 0.105, 0.08, 104)] + _all([48, 60, 64, 67, 72, 76], e, 0.1, 116), 1.0), (48, _all([60, 64, 67, 72], e, 0.34, 92), 0.5)], 1.4, 0.14, 0.9)
    return cut(lay((st, 0.0, 1.0), (harp_chord([60, 67, 72, 76, 79], 0.012, 1.1), e, 0.55), (die(note('glock_soft', 88, 1.0), 0.8), e, 0.26), (die(note('glock_soft', 91, 1.0), 0.8), e + 0.10, 0.18 + 0.04 * k)), 1.2, 0.5)
@opt('work_great', 'C', 'Wood running up into a bright chord', 2)
def great_c(r, k):
    e = 0.24; L = [(die(note('marimba', m, 0.4), 0.14), t, g) for m, t, g in [(72, 0.0, 0.6), (76, 0.08, 0.68), (79, 0.16, 0.76)]] + [(die(note('marimba', m, 0.7), 0.42), e, g) for m, g in [(84, 1.0), (76, 0.7), (72, 0.7)]]
    return cut(room(lay(*L, (harp_chord([48, 60, 67], 0.01, 1.1), e, 0.6), (die(note('glock_soft', 96, 1.0), 0.8), e + 0.004, 0.26 + 0.04 * k), (die(rec('Tamb1_Hit_v1_rr1_Mid', 0, 0.3), 0.16), e, 0.08)), 0.02, 0.12, 0.5, 5, 5000), 1.25, 0.55)

# ------------------------------------------------------------------ 2.1.2: "i dont like the sound when a customer is ready to checkout" (two knocks on wood and a low thumb piano: dull, and it never said "counter")
def tap(r, semis, t60=0.9):
    """One tap on the little brass bell that stands on the counter: the button goes down, and it rings. A small bell from Nepal, whose two notes lie as far apart as those of a desk bell."""
    b = under(pitch(rec('HB_1'), semis), 5200, 2); low, high = under(b, 2300, 4), hp(b, 2300, 4)      # (what lies on top dies first, as it does when a bell stands on a felt foot)
    return lay((die(low, t60, 0.03), 0.0, 1.0), (die(high, t60 * 0.7, 0.01), 0.0, 0.62), (die(under(hp(rec('wood_click_mp'), 700), 4200), 0.018), 0.0, 0.16))
@opt('checkout', 'A', 'One tap on the little bell on the counter', 2)
def check_a(r, k): return cut(room(tap(r, 3 + 0.3 * k), 0.010, 0.09, 0.22, 5, 4200), 0.75, 0.42)
@opt('checkout', 'B', 'Two quick taps on the bell', 2)
def check_b(r, k): return cut(room(lay((tap(r, 3 + 0.3 * k, 0.40), 0.0, 0.72), (tap(r, 3 + 0.3 * k, 0.85), 0.13, 1.0)), 0.010, 0.09, 0.22, 5, 4200), 0.85, 0.42)
@opt('checkout', 'C', 'A coin tapped twice on the wood', 2)
def check_c(r, k):
    c = lambda s: lay((die(under(hp(pitch(rec('Silverware Ting 2'), s - 2), 1500), 7000), 0.09), 0.0, 0.7), (under(ring(r, s - 6, 0.13), 7000), 0.0, 0.6), (die(lp(pitch(rec('wood_click_mp'), -5), 1600), 0.05), 0.0, 0.9))
    return cut(room(lay((c(0 + 0.4 * k), 0.0, 0.8), (c(1.5 + 0.4 * k), 0.13, 1.0)), 0.010, 0.09, 0.2, 5, 5200), 0.42, 0.2)

# ------------------------------------------------------------------ 2.1.3: "i dont like the sound that plays when a new card is revealed from transmuting essence and learning one". He heard up to four
# at once there: a thud, the tune of a match won, a harp or a swell of strings, and a stamp. Now it is one sound, and short: the card snaps over and rings once, all of it together and nothing climbing;
# there is more in it the rarer the card (learn: Common; learn_fine: Uncommon and Rare; learn_grand: Epic and Mythic).
def snap(r, k, s=0.0):
    """A stiff card turned over between two fingers: a quick edge of paper, and the flat of it coming down."""
    e = hp(pitch(bit('Riffle Turn Page 1', [1.528, 1.968, 2.308][k % 3], 0.060, 0.003, 0.03), 3 + s), 900, 3); return lay((e, 0.0, 0.8), (cover(k, 8 + s, 0.045, 2600), 0.030, 0.9), (die(hp(rec('Cut Paper 5', 0, 0.05), 1800), 0.012), 0.030, 0.35))
def shine(k, semis, t60=0.5): return die(hp(pitch(rec(['BellTree_Hit_C5_rr1_Mid', 'BellTree_Hit_D5_rr1_Mid', 'BellTree_Hit_C5_rr1_Mid'][k % 3]), semis - [0, 2, 0][k % 3]), 1500, 3), t60, 0.006)
def pluck(m, t60=0.5): return die(note('concert', m, t60 * 1.5), t60, 0.015)
def bell(m, t60=0.6): return die(note('glock_soft', m, t60 * 1.5), t60, 0.01)
E0 = 0.045                                                      # the card is over: everything rings here
@opt('learn', 'A', 'The card snaps over, with a harp string and a small bell', 3)
def learn_a(r, k): return cut(room(lay((snap(r, k), 0.0, 0.9), (pluck(72, 0.42), E0, 0.9), (pluck(76, 0.42), E0 + 0.004, 0.9), (bell(88, 0.45), E0, 0.42), (shine(k, 12, 0.25), E0, 0.10)), 0.012, 0.10, 0.28, 5, 5400), 0.62, 0.32)
@opt('learn_fine', 'A', 'The card snaps over, with a harp chord and two bells', 3)
def learnf_a(r, k): return cut(room(lay((snap(r, k), 0.0, 0.8), (harp_chord([60, 67, 72, 76, 79], 0.004, 0.75), E0, 1.0), (bell(88, 0.7), E0, 0.46), (bell(91, 0.6), E0, 0.30), (shine(k, 12, 0.4), E0, 0.16)), 0.016, 0.12, 0.4, 5, 5400), 0.95, 0.5)
@opt('learn_grand', 'A', 'The whole harp at once, bells, and a soft cymbal', 2)
def learng_a(r, k): return cut(room(lay((snap(r, k), 0.0, 0.7), (harp_chord([48, 55, 60, 64, 67, 72, 76, 84], 0.004, 1.3), E0, 1.0), (bell(88, 1.0), E0, 0.46), (bell(91, 1.0), E0, 0.40), (bell(96, 1.0), E0, 0.34 + 0.05 * k), (shine(k, 12, 0.8), E0, 0.22), (drum('HDrumL_Hit_v2_rr%d_Sum' % (1 + k), 0, 0.4, 500), E0, 0.36), (crash(0, 0.8)[0], E0, 0.10)), 0.022, 0.14, 0.6, 5, 5400), 1.4, 0.7)
@opt('learn', 'B', 'The card snaps over, and a finger cymbal rings', 3)
def learn_b(r, k): return cut(room(lay((snap(r, k, 1), 0.0, 1.0), (ring(r, -4 + 0.4 * k, 0.34), E0, 0.62), (bell(84, 0.35), E0, 0.34)), 0.010, 0.09, 0.22, 5, 5600), 0.5, 0.28)
@opt('learn_fine', 'B', 'The card snaps over, with two finger cymbals and small bells', 3)
def learnf_b(r, k): return cut(room(lay((snap(r, k, 1), 0.0, 0.9), (ring(r, -4 + 0.3 * k, 0.5), E0, 0.6), (ring(r, 0 + 0.3 * k, 0.4), E0, 0.42), (bell(84, 0.6), E0, 0.5), (bell(88, 0.6), E0, 0.42)), 0.012, 0.10, 0.3, 5, 5600), 0.75, 0.42)
@opt('learn_grand', 'B', 'Cymbals, bells and one deep string', 2)
def learng_b(r, k): return cut(room(lay((snap(r, k, 1), 0.0, 0.8), (ring(r, -4, 0.8), E0, 0.55), (ring(r, 0, 0.7), E0, 0.45), (bell(84, 1.0), E0, 0.55), (bell(88, 1.0), E0, 0.5), (bell(91, 1.0), E0, 0.42), (pluck(48, 1.2), E0, 0.8), (pluck(60, 1.0), E0, 0.6), (crash(0, 1.0)[0], E0, 0.16)), 0.02, 0.13, 0.55, 5, 5600), 1.25, 0.65)
@opt('learn', 'C', 'The card snaps over, with a warm note on wood', 3)
def learn_c(r, k): return cut(room(lay((snap(r, k), 0.0, 0.9), (die(note('marimba', 72, 0.6), 0.28), E0, 0.9), (die(note('marimba', 79, 0.6), 0.26), E0, 0.75), (note('kalimba', 84, 0.7, 0.4), E0, 0.35)), 0.012, 0.09, 0.22, 5, 4800), 0.5, 0.26)
@opt('learn_fine', 'C', 'The card snaps over, with a warm chord on wood', 3)
def learnf_c(r, k): return cut(room(lay((snap(r, k), 0.0, 0.8), *[(die(note('marimba', m, 0.7), 0.36), E0, 0.8) for m in (60, 72, 76, 79)], (note('kalimba', 84, 0.9, 0.6), E0, 0.45), (bell(88, 0.5), E0, 0.18)), 0.014, 0.10, 0.3, 5, 4800), 0.75, 0.4)
@opt('learn_grand', 'C', 'Wood, strings and one drum, all together', 2)
def learng_c(r, k): return cut(room(lay((snap(r, k), 0.0, 0.7), *[(die(note('marimba', m, 0.9), 0.5), E0, 0.7) for m in (60, 67, 72, 76, 84)], (harp_chord([48, 60, 64, 72, 79], 0.004, 1.1), E0, 0.8), (bell(88, 0.8), E0, 0.28), (drum('HDrumL_Hit_v2_rr%d_Sum' % (1 + k), 0, 0.4, 500), E0, 0.45)), 0.02, 0.12, 0.5, 5, 5000), 1.15, 0.6)

# ------------------------------------------------------------------ what the game has
def _take(name):
    says, fn, n = OPT[name][PICK[name]]; return n, lambda r, k: fn(r, k)
for _n in PICK:
    if _n in ('cave_in', 'pack_tear') and set_dig is None: continue
    _c, _f = _take(_n); snd(_n, _c)(_f)
