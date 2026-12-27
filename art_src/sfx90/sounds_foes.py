"""1.23.0: what enemies sound like when they fight. (One bright tick used to stand for all sixty of them.)

    ready_*   the moment before the blow, which is the player's to act on: whatever it strikes with, made ready. All of them speak within a few
              thousandths of a second and are over in a quarter of one, so that they all say "now", each in its own way.
    foe_*     the blow itself going through the air, loudest about seven hundredths of a second in, which is when it lands (Creature.HIT_AT)
    shot_*    what is spat, thrown or cast
    gather_*  a spell being gathered, by its element, and  blast_*  the ground going up when it lands
    v_*       the voices of the peoples, and of what buzzes and what haunts: a grunt of effort as they draw back

Which enemy has which is in src/foe_voice.gd. Loudness is set in data/audio_mix.json, by hand (python3 foe_levels.py puts new names in).
"""
from kit import *
from reg import snd
from sounds_shop import wood, board, metal, tick, creak, bubbles
from sounds_fight import swing, shimmer, breathy, glass_grain
from sounds_life import voice, contour


def out(x, lo=120, hi=10000, wet=0.07, drive=0.0, fade=0.025, space='field'): return finish(x, lo, hi, drive=drive, space=space, wet=wet, fade=fade)


# ------------------------------------------------------------------ made ready
@snd('ready_blade', 4, limit=3.0)
def ready_blade(r, k):
    """Steel turned in the hand, its edge catching: a short scrape that climbs, and the blade's own thin ring after it."""
    f = [2350, 2720, 2080, 2520][k]; d = [0.085, 0.07, 0.1, 0.08][k]
    snap = place(tick(r, 2200, 10000, 0.004) * 0.6, crackle(r, 0.05, 1000, 500, 3200, swell(0.05, 0.25, 1, 1.3), 0.002) * 0.35)
    edge = friction(r, d, 2600 + 250 * k, 9500, 150, swell(d, 0.72, 1.3, 1.5)) * 0.55; ringing = metal(r, f, 0.17, 0.00012, 0.22, R_PLATE, 0.002, 0.7) * 0.30
    return out(place(snap, edge, (ringing, d * 0.6)), 300, 13000)

@snd('ready_club', 4, limit=3.0)
def ready_club(r, k):
    """A heavy stick hefted: the haft knocks into the palm and creaks as it goes up."""
    knock = place(board(r, [235, 268, 212, 250][k], 0.055, 0.0018, 0.13) * 0.9, thump(r, 118, 0.05, 0.004, 0.2) * 0.45, tick(r, 1300, 6500, 0.004) * 0.45)
    c = creak(r, 0.13, 70 + 12 * k, 150, (440, 980, 1950), 0.016, swell(0.13, 0.5, 1.1, 1.3)) * 0.38; lift = whoosh(r, 0.15, 260, 1100, 0.6, 1.5, 1.8, 1.8, 0.12) * 0.35
    return out(place(knock, (c, 0.025), (lift, 0.02)), 110, 8500)

@snd('ready_spear', 4, limit=3.0)
def ready_spear(r, k):
    """The shaft runs back through the hand and stops: a dry slide, a knock of wood, a glint of the point."""
    d = [0.1, 0.085, 0.115, 0.095][k]
    slide = friction(r, d, 800, 4300, 90, swell(d, 0.7, 1.2, 1.0)) * 0.55; tap = place(wood(r, [760, 850, 690, 805][k], 0.045, 0.0005, 0.09) * 0.7, tick(r, 1800, 8000, 0.004) * 0.4)
    point = metal(r, 3350 + 160 * k, 0.09, 0.0001, 0.13, R_GLOCK, 0.0, 0.8) * 0.10
    return out(place(tick(r, 1500, 7000, 0.004) * 0.45, slide, (tap, d * 0.85), (point, d * 0.85)), 220, 11000)

@snd('ready_claw', 4, limit=3.0)
def ready_claw(r, k):
    """Claws raked once over hard ground, three or four of them a hair apart."""
    n = [3, 4, 3, 4][k]; parts = [tick(r, 1800, 9000, 0.004) * 0.5]
    for i in range(n): parts.append((friction(r, 0.055, 1500 + 260 * i, 7200, 190, swell(0.055, 0.25, 1.0, 1.5)) * (0.65 - 0.08 * i), i * [0.022, 0.018, 0.027, 0.02][k]))
    grit = gravel(r, 0.1, 230, swell(0.1, 0.3, 1, 1.2), 1200, 6000)[:N(0.13)] * 0.28; weight = thump(r, 135, 0.04, 0.004, 0.2) * 0.3
    return out(place(*parts, (grit, 0.01), weight), 180, 11000)

@snd('ready_fang', 4, limit=3.0)
def ready_fang(r, k):
    """Jaws come unstuck: a wet click and a quick breath drawn in between the teeth."""
    f = [980, 860, 1100, 920][k]; d = 0.15
    click = place(tick(r, 1600, 8000, 0.004) * 0.6, wood(r, f, 0.02, 0.0004, 0.05) * 0.45, (bubble(r, f * 0.8, 0.03, 0.9) * 0.4, 0.008)); wet = crackle(r, 0.07, 1500, 900, 5200, adsr_exp(0.07, 0.003, 0.05), 0.0012) * 0.4
    mouth = np.linspace(600, 1500 + 120 * k, N(d)); breath = formants(white(r, d), [(mouth, 260, 1.0), (mouth * 2.3, 600, 0.6)]) * swell(d, 0.6, 1.5, 1.6); breath = norm(breath, 0.34)
    return out(place(click, wet, (breath, 0.012)), 260, 10000)

@snd('ready_sting', 4, limit=2.0)
def ready_sting(r, k):
    """Wings run up all at once: a buzz that climbs and stops dead."""
    d = [0.17, 0.15, 0.19, 0.16][k]; f0 = np.linspace([175, 200, 160, 188][k], [320, 350, 290, 335][k], N(d)); e = env(d, [(0, 0), (0.006, 0.9), (d * 0.7, 1.0), (d, 0)], 1.0)
    x = voice(r, d, f0, [(1500, 520, 1.0), (3100, 900, 0.75), (5400, 1500, 0.3)], 0.22, 0.02, 0.25, 0.12, 0.0, e, 0.45, 0.25)
    return out(place(tick(r, 2400, 9000, 0.004) * 0.12, norm(x, 0.8)), 420, 10500)

@snd('ready_snap', 4, limit=4.0)
def ready_snap(r, k):
    """A pincer worked open and shut, twice, hard."""
    f = [1180, 1320, 1050, 1240][k]; gap = [0.062, 0.05, 0.074, 0.058][k]
    def clack(a, q): return place(wood(r, f * q, 0.022, 0.00025, 0.06, R_STONE, 0.04) * a, board(r, 320 * q, 0.03, 0.0012, 0.07) * 0.5 * a, tick(r, 2200, 10000, 0.003) * 0.6 * a)
    return out(place(clack(1.0, 1.0), (clack(0.8, 1.16), gap)), 200, 11000)

@snd('ready_stone', 4, limit=4.0)
def ready_stone(r, k):
    """A block of stone turned on another: a knock, and the grind of it."""
    f = [430, 390, 480, 410][k]; d = 0.17
    knock = place(ring(mallet(r, 0.0006, noise=0.4), modes(f, R_STONE, 0.05, None, 0.9, r, 0.05), 0.12) * 0.9, tick(r, 1400, 7000, 0.004) * 0.5, thump(r, 92, 0.07, 0.006, 0.3) * 0.6)
    grind = friction(r, d, 260, 2400, 42, env(d, [(0, 0), (0.03, 1), (d * 0.7, 0.7), (d, 0)])) * 0.55; grit = gravel(r, 0.14, 120, swell(0.14, 0.4, 1, 1), 1000, 4500)[:N(0.17)] * 0.22
    return out(place(knock, (grind, 0.015), (grit, 0.02)), 75, 7500, drive=1.3)

@snd('ready_wood', 4, limit=3.0)
def ready_wood(r, k):
    """Something grown bends back on itself: green wood creaking, fibres giving."""
    d = [0.19, 0.17, 0.2, 0.18][k]
    c = creak(r, d, [95, 110, 84, 102][k], 42, (270, 650, 1480), 0.028, env(d, [(0, 0), (0.008, 1.0), (d * 0.6, 0.8), (d, 0)])) * 0.8; fibre = crackle(r, d, 900, 900, 5200, swell(d, 0.35, 1, 1.2), 0.0014) * 0.45
    return out(place(tick(r, 1100, 6000, 0.005) * 0.5, board(r, 190 + 14 * k, 0.05, 0.003, 0.1) * 0.35, c, fibre), 120, 8000)

@snd('ready_beak', 4, limit=3.0)
def ready_beak(r, k):
    """A beak clacks twice and the wings are thrown open."""
    f = [1900, 2080, 1740, 1980][k]; clack = lambda a, q: place(wood(r, f * q, 0.014, 0.0002, 0.035) * a, tick(r, 2600, 9500, 0.003) * 0.5 * a)
    flap = lp(whoosh(r, 0.14, 180, 900, 0.35, 1.1, 1.3, 1.9, 0.1, 0.6), 2600) * 0.7; quill = crackle(r, 0.1, 700, 1500, 6000, swell(0.1, 0.35, 1, 1.4), 0.001) * 0.2
    return out(place(clack(0.8, 1.0), (clack(0.65, 0.92), 0.045 + 0.006 * k), (flap, 0.02), (quill, 0.025)), 150, 10000)

@snd('ready_ghost', 4, limit=2.0)
def ready_ghost(r, k):
    """The air goes cold: a hollow breath sucked in, gone as soon as it is loud."""
    d = [0.21, 0.19, 0.23, 0.2][k]; b = [330.0, 370.0, 311.1, 349.2][k]; e = env(d, [(0, 0.0), (0.01, 0.85), (d * 0.7, 1.0), (d, 0)], 1.2)
    v = breathy(r, d, [b, b * 1.189, b * 2.0, b * 2.83], 15.0, e) * 0.9; glass = place(*[(glass_grain(r, b * q, 0.22, 0.09), t) for q, t in ((6.1, 0.0), (7.3, 0.05), (8.9, 0.1))])
    return out(place(tick(r, 2200, 9000, 0.003) * 0.14, v, glass * 0.5), 200, 9000, 0.12, space='hall')

@snd('ready_bow', 4, limit=3.0)
def ready_bow(r, k):
    """The last inch of the draw: the limbs creak, the string goes tight, and it is held."""
    d = [0.15, 0.135, 0.165, 0.145][k]; e = env(d, [(0, 0), (0.006, 0.8), (d * 0.75, 1.0), (d, 0)], 1.1)
    c = creak(r, d, 60 + 8 * k, 210, (560, 1250, 2500), 0.012, e) * 0.6; s = svf(white(r, d), np.geomspace(480, 860 + 60 * k, N(d)), 20.0) / 20.0 * e ** 2 * 3.2; stop = place(tick(r, 1600, 8000, 0.004) * 0.5, pluck(r, 196 + 14 * k, 0.09, 0.4, 0.08, 0.2) * 0.5)
    return out(place(tick(r, 1600, 8000, 0.004) * 0.45, c, s, (stop, d * 0.8)), 220, 9000)

@snd('ready_gulp', 4, limit=2.0)
def ready_gulp(r, k):
    """A throat filling: two or three gulps, each higher, with something in it."""
    b = [230, 260, 205, 245][k]; n = [3, 2, 3, 3][k]; parts = [tick(r, 1100, 5000, 0.004) * 0.3]
    for i in range(n): parts.append((place(bubble(r, b * 1.38 ** i, 0.05, 0.9) * 0.8, bubble(r, b * 2.3 * 1.3 ** i, 0.025, 0.8) * 0.4), i * 0.045))
    slop = crackle(r, 0.15, 900, 500, 3600, swell(0.15, 0.5, 1, 1.2), 0.0018) * 0.5
    return out(place(*parts, (slop, 0.0)), 130, 7000, drive=1.4)

@snd('ready_rush', 4, limit=3.0)
def ready_rush(r, k):
    """A hoof tears at the turf and the breath goes out through the nose."""
    scrape = place(friction(r, 0.08, 350, 3200, 70, swell(0.08, 0.35, 1, 1.2)) * 0.8, crackle(r, 0.09, 1400, 700, 4500, swell(0.09, 0.4, 1, 1.2), 0.0015) * 0.4, thump(r, 105 + 8 * k, 0.05, 0.004, 0.25) * 0.55)
    d = [0.12, 0.1, 0.13, 0.11][k]; nose = formants(white(r, d), [(np.linspace(820, 560, N(d)), 200, 1.0), (1750, 350, 0.5), (3300, 700, 0.25)]); nose = norm(nose, 0.55) * env(d, [(0, 0), (0.01, 1), (d * 0.4, 0.7), (d, 0)], 1.3)
    flutter = 1 + 0.5 * np.sin(2 * np.pi * (34 + 3 * k) * T(d)); return out(place(tick(r, 900, 5000, 0.005) * 0.4, scrape, (nose * flutter, 0.045)), 95, 8000)

@snd('ready_magic', 4, limit=2.0)
def ready_magic(r, k):
    """A spell comes to a point: a pinch of glass climbing, and the air pulled in after it."""
    sc = [[783.99, 1174.7, 1568.0], [880.0, 1318.5, 1760.0], [698.5, 1046.5, 1396.9], [830.6, 1244.5, 1661.2]][k]; d = 0.17
    climb = place(*[(glass_grain(r, f, 0.45, 0.11), i * 0.034) for i, f in enumerate(sc)]); pull = whoosh(r, d, 500, 4200, 0.8, 1.6, 1.9, 2.4, 0.3) * 0.5; v = breathy(r, d, [f / 2 for f in sc], 20.0, env(d, [(0, 0.1), (d * 0.8, 1), (d, 0)], 1.6)) * 0.4
    return out(place(tick(r, 2600, 10000, 0.003) * 0.3, climb * 0.7, pull, v), 260, 12000, 0.1, space='hall')


# ------------------------------------------------------------------ the blow
@snd('foe_slash', 3)
def foe_slash(r, k):
    """A blade swung by somebody who means it: rougher and lower than the hero's own, with a ragged edge to it."""
    d = [0.165, 0.18, 0.155][k]; w = whoosh(r, d, 330, [2050, 1850, 2300][k], 0.44, 1.6, 2.0, 1.8, 0.2, 0.35, 0.22); rag = 1 + 0.35 * lp(r.standard_normal(len(w)), 90) * 4
    return out(place(crackle(r, 0.05, 900, 400, 3200, swell(0.05, 0.3, 1, 1.3), 0.002) * 0.4, w * rag), 130, 10500)

@snd('foe_club', 3)
def foe_club(r, k):
    """Wood, a lot of it, coming round."""
    return out(place(crackle(r, 0.05, 800, 300, 2500, swell(0.05, 0.3, 1, 1.3), 0.002) * 0.4, whoosh(r, [0.2, 0.22, 0.185][k], 130, [880, 780, 980][k], 0.4, 1.2, 1.9, 1.7, 0.08, 1.0)), 60, 6500, drive=1.3)

@snd('foe_jab', 3)
def foe_jab(r, k):
    """A point driven straight: short, tight, gone."""
    return out(place(crackle(r, 0.03, 1200, 600, 4000, swell(0.03, 0.3, 1, 1.3), 0.0015) * 0.45, (whoosh(r, [0.105, 0.095, 0.115][k], 700, [3900, 4300, 3500][k], 0.55, 2.2, 2.2, 2.0, 0.3, 0.2, 0.1), 0.01)), 200, 11500)

@snd('foe_rip', 3)
def foe_rip(r, k):
    """Claws: three cuts through the air, so close together that they are one."""
    parts = [(whoosh(r, 0.09, 900 + 150 * i, [4600, 5000, 4200][k] - 500 * i, 0.5, 2.0, 1.9, 1.8, 0.35) * (1.0 - 0.15 * i), 0.012 + i * [0.024, 0.02, 0.028][k]) for i in range(3)]
    return out(place(*parts, (crackle(r, 0.1, 1100, 1800, 7000, swell(0.1, 0.5, 1, 1.4), 0.0009) * 0.25, 0.02)), 260, 11500)

@snd('foe_bite', 3, limit=3.0)
def foe_bite(r, k):
    """Jaws shut on whatever is there: a lunge of air, teeth meeting, something wet."""
    f = [820, 730, 910][k]; air = whoosh(r, 0.1, 300, 1700, 0.6, 1.4, 1.8, 1.8, 0.12, 0.4) * 0.6
    snap_ = place(wood(r, f, 0.025, 0.0004, 0.06) * 0.8, board(r, f * 0.3, 0.035, 0.002, 0.08) * 0.7, tick(r, 1600, 8000, 0.004) * 0.5, crunch(r, 0.04, 500, 3200, 0.009) * 0.4, (crackle(r, 0.07, 1500, 700, 4200, adsr_exp(0.07, 0.004, 0.05), 0.0014) * 0.4, 0.006))
    return out(place(air, (snap_, 0.062)), 110, 8500, drive=1.3)

@snd('foe_zip', 3, limit=2.0)
def foe_zip(r, k):
    """A sting goes in: a dart of wings, falling as it passes."""
    d = [0.13, 0.12, 0.14][k]; f0 = np.linspace([410, 440, 380][k], [230, 250, 215][k], N(d)); x = voice(r, d, f0, [(1700, 520, 1.0), (3500, 1000, 0.7), (6000, 1600, 0.3)], 0.3, 0.02, 0.2, 0.1, 0.0, swell(d, 0.5, 1.6, 1.6), 0.45, 0.2)
    return out(place(norm(x, 0.6), whoosh(r, d, 900, 4800, 0.52, 2.0, 2.0, 2.0, 0.35) * 0.6), 400, 11000)

@snd('foe_pinch', 3, limit=4.0)
def foe_pinch(r, k):
    """A pincer closes with all its weight behind it."""
    f = [940, 860, 1030][k]; air = whoosh(r, 0.09, 350, 1500, 0.6, 1.4, 1.8, 1.8, 0.1, 0.3) * 0.4
    shut = place(wood(r, f, 0.035, 0.00022, 0.08, R_STONE, 0.04) * 1.0, board(r, 210, 0.045, 0.0015, 0.1) * 0.8, tick(r, 2000, 10000, 0.004) * 0.7, (crackle(r, 0.04, 2500, 1800, 8000, adsr_exp(0.04, 0.001, 0.025), 0.0007) * 0.4, 0.002))
    return out(place(air, (shut, 0.06)), 120, 10500, drive=1.3)

@snd('foe_smash', 3, limit=4.0)
def foe_smash(r, k):
    """A fist of rock or a great arm comes down: the push of air, the ground giving, chips."""
    air = whoosh(r, 0.13, 110, 700, 0.6, 1.1, 1.7, 1.6, 0.06, 1.0) * 0.7; hit = place(thump(r, [82, 74, 90][k], 0.15, 0.008, 0.45) * 1.0, ring(mallet(r, 0.0008, noise=0.4), modes(310 + 25 * k, R_STONE, 0.05, None, 0.9, r, 0.05), 0.1) * 0.45, lp(crunch(r, 0.06, 300, 2600, 0.015), 2600) * 0.5)
    chips = gravel(r, 0.18, 90, env(0.18, [(0, 0.2), (0.03, 1), (0.18, 0)]), 1100, 4500)[:N(0.24)] * 0.22
    return out(place(air, (hit, 0.065), (chips, 0.08)), 45, 7000, drive=1.5, fade=0.04)

@snd('foe_whump', 3, limit=3.0)
def foe_whump(r, k):
    """A soft heavy body thrown forward: bark, cap and roots."""
    air = whoosh(r, 0.14, 150, 850, 0.55, 1.1, 1.7, 1.6, 0.08, 0.9) * 0.8; hit = place(thump(r, [104, 95, 113][k], 0.09, 0.009, 0.3) * 0.8, board(r, 165 + 12 * k, 0.05, 0.004, 0.1) * 0.5, crackle(r, 0.12, 1300, 600, 4200, adsr_exp(0.12, 0.004, 0.09), 0.0016) * 0.4)
    return out(place(air, (hit, 0.06)), 60, 6000, drive=1.3)

@snd('foe_peck', 3, limit=3.0)
def foe_peck(r, k):
    """A beak stabs down and the wings beat once behind it."""
    f = [1650, 1500, 1800][k]; flap = lp(whoosh(r, 0.13, 200, 1100, 0.45, 1.1, 1.5, 1.8, 0.1, 0.5), 3000) * 0.7
    return out(place(flap, (place(wood(r, f, 0.016, 0.0002, 0.04) * 0.9, tick(r, 2200, 9500, 0.004) * 0.6, board(r, 420, 0.02, 0.001, 0.05) * 0.4), 0.062)), 170, 10000)

@snd('foe_chill', 3)
def foe_chill(r, k):
    """A hand with nothing in it passes through you: air that falls in pitch, and frost."""
    d = [0.2, 0.22, 0.185][k]; b = [494.0, 440.0, 523.3][k]; e = swell(d, 0.38, 1.6, 1.6); x = pink(r, d); v = sum(svf(x, np.geomspace(b * q * 1.35, b * q * 0.8, N(d)), 12.0) / 12.0 for q in (1.0, 1.5, 2.02)) * 3.2 * e
    return out(place(whoosh(r, d, 400, 2600, 0.38, 1.4, 1.7, 1.7, 0.2) * 0.55, v, (shimmer(r, 0.12, 60, 2500, 7000, adsr_exp(0.12, 0.004, 0.09)) * 0.14, 0.05)), 200, 10000, 0.12, space='hall')


# ------------------------------------------------------------------ what is spat, thrown and cast
@snd('shot_spit', 3, limit=2.0)
def shot_spit(r, k):
    """Out it comes: a wet pop at the lips and a glob on its way."""
    f = [420, 370, 480][k]; pop = place(tick(r, 900, 6000, 0.005) * 0.7, bubble(r, f, 0.05, 1.3) * 0.9, crunch(r, 0.03, 500, 3500, 0.007) * 0.5)
    glob = crackle(r, 0.12, 1100, 500, 4200, swell(0.12, 0.2, 1, 1.5), 0.0018) * 0.45; air = whoosh(r, 0.14, 500, 2100, 0.25, 1.4, 1.3, 2.0, 0.2) * 0.45
    return out(place(pop, (glob, 0.008), (air, 0.01)), 150, 8500, drive=1.3)

@snd('shot_fire', 3)
def shot_fire(r, k):
    """A handful of fire let go: a soft whoof, and it crackles off."""
    d = [0.26, 0.24, 0.29][k]; roar = lp(pink(r, d), 1900 + 200 * k) * env(d, [(0, 0), (0.012, 1), (0.07, 0.55), (d, 0)], 1.5) * 0.8; push = thump(r, 128 - 8 * k, 0.09, 0.009, 0.5) * 0.55
    return out(place(push, roar, whoosh(r, d * 0.8, 350, 1900, 0.2, 1.2, 1.3, 2.0, 0.15, 0.4) * 0.6, crackle(r, d, 320, 1500, 7500, env(d, [(0, 0.3), (0.05, 1), (d, 0)]), 0.001) * 0.4), 75, 8500)

@snd('shot_ice', 3)
def shot_ice(r, k):
    """A sliver of ice flicked away: a snap of frost and a cold little ring."""
    f = [2093.0, 2349.3, 1864.7][k]; return out(place(tick(r, 2600, 11000, 0.003) * 0.5, crackle(r, 0.05, 1800, 2500, 9000, adsr_exp(0.05, 0.001, 0.035), 0.0006) * 0.4, glass_grain(r, f, 0.4, 0.12), (glass_grain(r, f * 1.335, 0.22, 0.1), 0.02), whoosh(r, 0.13, 1100, 4600, 0.3, 1.6, 1.4, 2.0, 0.35) * 0.6), 320, 12000, 0.09, space='hall')

@snd('shot_puff', 3)
def shot_puff(r, k):
    """A cap lets go of its dust: a soft puff with nothing hard in it."""
    d = [0.22, 0.2, 0.25][k]; puff = svf(pink(r, d), np.geomspace([1500, 1700, 1300][k], 320, N(d)), 0.9, 'lp') * env(d, [(0, 0), (0.014, 1), (d, 0)], 1.8); pop = bubble(r, 260 + 30 * k, 0.05, 0.6) * 0.4
    return out(place(pop, puff, (crackle(r, d, 350, 2200, 7000, env(d, [(0, 0), (0.05, 1), (d, 0)], 1.4), 0.0007) * 0.12, 0.01)), 110, 7500)

@snd('shot_rock', 3, limit=2.0)
def shot_rock(r, k):
    """A stone leaves the hand: a sleeve, a turn in the air, a chip knocked off it."""
    return out(place(crackle(r, 0.05, 1000, 400, 3500, swell(0.05, 0.3, 1, 1.3), 0.002) * 0.6, whoosh(r, 0.16, 280, [1500, 1350, 1700][k], 0.35, 1.5, 1.7, 1.9, 0.16, 0.5), (ring(mallet(r, 0.0002, noise=0.4), modes([1350, 1200, 1500][k], R_STONE, 0.02, None, 1.0, r, 0.05), 0.05) * 0.3, 0.012)), 120, 9500)

@snd('shot_spark', 3, limit=2.0)
def shot_spark(r, k):
    """A bolt jumps the gap: a snap, a buzz, gone."""
    d = [0.13, 0.115, 0.145][k]; hum = voice(r, d, np.geomspace([240, 270, 215][k], [120, 135, 108][k], N(d)), [(1900, 700, 1.0), (4200, 1300, 0.8), (7000, 2000, 0.4)], 0.5, 0.08, 0.6, 0.3, 0.3, adsr_exp(d, 0.001, 0.12), 0.35, 0.7)
    return out(place(tick(r, 1500, 12000, 0.005) * 0.8, crackle(r, d, 1500, 1800, 11000, adsr_exp(d, 0.001, 0.1), 0.0005) * 0.7, norm(hum, 0.45)), 300, 13000)

@snd('shot_wind', 3)
def shot_wind(r, k):
    """A ball of air, or of water: a hollow push."""
    d = [0.19, 0.17, 0.21][k]; f = np.geomspace([300, 340, 265][k], [620, 700, 540][k], N(d)); tube = svf(pink(r, d), f, 7.0) / 3.0 * env(d, [(0, 0), (0.012, 1), (d, 0)], 1.5); return out(place(thump(r, 150, 0.05, 0.006, 0.4) * 0.35, tube, whoosh(r, d, 400, 1800, 0.25, 1.3, 1.3, 1.9, 0.18) * 0.5, (bubble(r, 520 + 60 * k, 0.04, 0.8) * 0.25, 0.02)), 130, 8500)

@snd('shot_flock', 3)
def shot_flock(r, k):
    """Wings or leaves let loose all together: a flutter."""
    d = [0.26, 0.24, 0.28][k]; beat = 0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(np.linspace(26 + 3 * k, 17, N(d))) / SR); e = env(d, [(0, 0), (0.012, 1), (d, 0)], 1.2)
    return out(place((bp(pink(r, d), 350, 2600) * beat ** 1.6 * e) * 0.8, crackle(r, d, 1100, 1200, 6500, e, 0.0011) * 0.45 * (0.35 + 0.65 * 1.0)), 180, 9000)


# ------------------------------------------------------------------ a spell gathered, by its element
def _rise(d, p=0.86): return env(d, [(0, 0.0), (0.015, 0.22), (d * p, 1.0), (d, 0)], 1.4)

@snd('gather_fire', 2)
def gather_fire(r, k):
    d = [0.52, 0.48][k]; e = _rise(d); return out(place(lp(brown(r, d), 700) * e * 0.8, svf(pink(r, d), np.geomspace(300, 1700, N(d)), 1.2) * e * 0.7, crackle(r, d, 380, 1300, 7500, e, 0.0011) * 0.8), 70, 8500)
@snd('gather_ice', 2)
def gather_ice(r, k):
    d = [0.5, 0.46][k]; e = _rise(d); sc = [[1174.7, 1396.9, 1760.0, 2093.0], [1046.5, 1244.5, 1568.0, 1864.7]][k]; return out(place(shimmer(r, d, 55, 1000, 7000, e, sc) * 0.5, whoosh(r, d, 700, 5200, 0.85, 1.4, 1.8, 2.2, 0.35) * 0.45, crackle(r, d, 500, 3000, 10000, e, 0.0006) * 0.3), 350, 12000, 0.14, space='hall')
@snd('gather_storm', 2)
def gather_storm(r, k):
    d = [0.5, 0.46][k]; e = _rise(d); hum = voice(r, d, np.geomspace([52, 58][k], [118, 130][k], N(d)), [(700, 300, 1.0), (1900, 800, 0.8), (4300, 1500, 0.4)], 0.25, 0.03, 0.4, 0.25, 0.0, e, 0.4, 0.4); return out(place(norm(hum, 0.6), crackle(r, d, 260, 1800, 11000, e ** 1.5, 0.0006) * 0.9), 110, 11000)
@snd('gather_shadow', 2)
def gather_shadow(r, k):
    d = [0.55, 0.5][k]; e = _rise(d, 0.9); b = [110.0, 98.0][k]; return out(place(breathy(r, d, [b * 2, b * 2.378, b * 3.0, b * 4.24], 13.0, e) * 0.9, lp(brown(r, d), 420) * e * 0.7, svf(white(r, d), np.geomspace(3200, 700, N(d)), 1.8) * e ** 2 * 0.16), 60, 6000, 0.14, space='hall')
@snd('gather_green', 2)
def gather_green(r, k):
    d = [0.5, 0.46][k]; e = _rise(d); turn = 0.55 + 0.45 * np.sin(2 * np.pi * np.cumsum(np.linspace(5, 13, N(d))) / SR); return out(place(crackle(r, d, 2100, 700, 6500, e * turn, 0.0013) * 0.9, creak(r, d, 30, 75, (300, 720, 1600), 0.02, e) * 0.35, bp(pink(r, d), 500, 3000) * e * turn * 0.25), 130, 9000)
@snd('gather_water', 2)
def gather_water(r, k):
    d = [0.52, 0.48][k]; e = _rise(d); drops = grains(r, d, 46, lambda rr, i: bubble(rr, 280 * 2 ** (i / 9.0) * rr.uniform(0.8, 1.3), None, 0.5, rr.uniform(0.3, 1.0)), e)[:N(d)]; return out(place(drops * 0.8, svf(pink(r, d), np.geomspace(350, 1500, N(d)), 1.6) * e * 0.4), 130, 8000)
@snd('gather_crystal', 2)
def gather_crystal(r, k):
    d = [0.52, 0.48][k]; e = _rise(d); sc = [[523.3, 784.0, 1046.5, 1318.5, 1568.0], [587.3, 880.0, 1174.7, 1480.0, 1760.0]][k]; return out(place(breathy(r, d, sc, 45.0, e) * 0.8, shimmer(r, d, 42, 700, 6000, e, sc) * 0.35), 240, 11000, 0.16, space='hall')
@snd('gather_earth', 2)
def gather_earth(r, k):
    d = [0.52, 0.48][k]; e = _rise(d); return out(place(lp(brown(r, d), 260) * e * 1.2, friction(r, d, 200, 1700, 30, e) * 0.6, gravel(r, d, 110, e, 800, 4200)[:N(d)] * 0.3), 42, 6000, drive=1.3)


# ------------------------------------------------------------------ the ground goes up, by element (fire has its boom)
@snd('blast_ice', 2, limit=3.0)
def blast_ice(r, k):
    """Ice bursts up through the ground: a crack, a spray of splinters."""
    shards = grains(r, 0.4, 85, lambda rr, i: glass_grain(rr, rr.uniform(1500, 5200), rr.uniform(0.1, 0.6), rr.uniform(0.04, 0.16)), env(0.4, [(0, 1), (0.06, 1), (0.4, 0)], 1.4))
    return out(place(crunch(r, 0.05, 900, 9000, 0.008) * 0.9, thump(r, 96 - 8 * k, 0.16, 0.008, 0.45) * 0.7, crackle(r, 0.18, 2200, 1800, 9000, adsr_exp(0.18, 0.001, 0.13), 0.0008) * 0.6, shards * 0.4), 60, 12000, 0.13, 1.4, 0.06, 'hall')
@snd('blast_storm', 2, limit=3.0)
def blast_storm(r, k):
    """Lightning on the spot: the crack of it, and the air closing again."""
    return out(place(crunch(r, 0.03, 700, 12000, 0.005) * 1.2, crackle(r, 0.22, 2600, 1200, 11000, adsr_exp(0.22, 0.001, 0.13), 0.0006) * 0.9, (lp(brown(r, 0.45), 520) * env(0.45, [(0, 0), (0.02, 1), (0.45, 0)], 1.7) * 0.9, 0.015), thump(r, 84 + 6 * k, 0.12, 0.006, 0.5) * 0.7), 45, 13000, 0.13, 1.5, 0.08)
@snd('blast_shadow', 2, limit=3.0)
def blast_shadow(r, k):
    """The dark opens and shuts: a low push with no edge to it, and a breath."""
    b = [130.8, 116.5][k]; return out(place(thump(r, 70 - 5 * k, 0.26, 0.018, 0.55) * 1.0, lp(pink(r, 0.4), 900) * env(0.4, [(0, 0), (0.02, 1), (0.4, 0)], 1.7) * 0.7, breathy(r, 0.42, [b * 2, b * 2.378, b * 3.56], 12.0, env(0.42, [(0, 0), (0.02, 1), (0.42, 0)], 1.3)) * 0.7), 40, 5500, 0.17, 1.4, 0.08, 'hall')
@snd('blast_green', 2, limit=3.0)
def blast_green(r, k):
    """Roots and spores come up at once."""
    return out(place(thump(r, 100 - 8 * k, 0.12, 0.01, 0.35) * 0.8, creak(r, 0.16, 120, 45, (240, 610, 1400), 0.03) * 0.5, crackle(r, 0.3, 1900, 600, 6000, env(0.3, [(0, 0.6), (0.02, 1), (0.3, 0)], 1.4), 0.0015) * 0.8, lp(pink(r, 0.25), 1400) * env(0.25, [(0, 0), (0.015, 1), (0.25, 0)], 1.8) * 0.5), 55, 8000, 0.08, 1.4, 0.05)
@snd('blast_water', 2, limit=3.0)
def blast_water(r, k):
    """A spout: the slap of it, and the drops coming down."""
    fall = bubbles(r, 0.4, 26, 350, 2200)[:N(0.45)]; return out(place(thump(r, 92 - 6 * k, 0.12, 0.012, 0.45) * 0.7, svf(pink(r, 0.32), np.geomspace(2600, 500, N(0.32)), 1.0) * env(0.32, [(0, 0), (0.008, 1), (0.32, 0)], 1.6) * 1.0, crackle(r, 0.3, 1300, 800, 6500, env(0.3, [(0, 0.5), (0.03, 1), (0.3, 0)], 1.3), 0.0014) * 0.5, (fall * 0.35, 0.06)), 55, 9000, 0.1, 1.3, 0.07)
@snd('blast_crystal', 2, limit=3.0)
def blast_crystal(r, k):
    """A prism stands up out of the ground and rings."""
    f = [587.3, 523.3][k]; return out(place(crunch(r, 0.03, 1200, 9000, 0.006) * 0.7, thump(r, 110, 0.1, 0.006, 0.4) * 0.6, place(*[glass_grain(r, f * q, a, 0.4) for q, a in ((1, 0.6), (1.5, 0.4), (2.0, 0.35), (2.52, 0.25), (4.0, 0.2))]) * 0.55, crackle(r, 0.12, 1700, 2500, 10000, adsr_exp(0.12, 0.001, 0.08), 0.0007) * 0.45), 80, 12500, 0.16, 1.2, 0.08, 'hall')
@snd('blast_earth', 2, limit=3.0)
def blast_earth(r, k):
    """The ground is thrown up and comes down again."""
    return out(place(thump(r, 68 - 5 * k, 0.24, 0.012, 0.55) * 1.1, lp(crunch(r, 0.1, 250, 3000, 0.025), 3000) * 0.8, friction(r, 0.2, 200, 1500, 40, adsr_exp(0.2, 0.004, 0.16)) * 0.5, (gravel(r, 0.42, 120, env(0.42, [(0, 0.2), (0.1, 1), (0.42, 0)], 1.2), 900, 4500)[:N(0.5)] * 0.3, 0.03)), 38, 7000, 0.09, 1.6, 0.08)


# ------------------------------------------------------------------ voices
def grunt(r, k, base, way, fl, d, e=None, breath=0.15, sub=0.0, fry=0.0, rough=0.2, shake=None, chest=0.0, jitter=0.02, oq=0.55):
    """One effort of one throat. way: the pitch through it, against base, at even steps. shake: (times a second, how far): a bleat, a whinny, water in the throat."""
    q = [1.0, 1.08, 0.93][k % 3]; dd = d * [1.0, 0.88, 1.1][k % 3]; n = len(way); w = way if k % 3 != 1 else [v * (1 + 0.06 * i) for i, v in enumerate(way)]
    f0 = contour(dd, [(dd * i / (n - 1.0), base * q * v) for i, v in enumerate(w)])
    if shake: f0 = f0 * (1 + shake[1] * np.sin(2 * np.pi * shake[0] * [1.0, 1.1, 0.92][k % 3] * T(dd)))
    ee = e(dd) if e else env(dd, [(0, 0), (0.012, 1.0), (dd * 0.55, 0.75), (dd, 0)], 1.1)
    if shake: ee = ee * (1 - 0.45 * (0.5 + 0.5 * np.sin(2 * np.pi * shake[0] * [1.0, 1.1, 0.92][k % 3] * T(dd) + 0.6)))
    m = [1.0, 1.05, 0.96][k % 3]; F = [((f * m if np.isscalar(f) else np.interp(np.linspace(0, 1, N(dd)), np.linspace(0, 1, len(f)), f) * m), b, g) for f, b, g in fl]
    x = voice(r, dd, f0, F, breath, jitter, 0.2, sub, fry, ee, oq, rough); x = x / (np.abs(x).max() + 1e-9)
    return x + lp(x, 420) * chest

@snd('v_goblin', 3)
def v_goblin(r, k): return out(grunt(r, k, 215, [0.85, 1.3, 1.0], [([520, 900, 700], 120, 1.0), (1750, 200, 0.7), (2950, 320, 0.3)], 0.2, breath=0.2, sub=0.25, rough=0.4), 150, 7500, drive=1.4)      # through the nose, cracked: "hyak"
@snd('v_satyr', 3)
def v_satyr(r, k): return out(grunt(r, k, 178, [1.05, 1.15, 0.92], [([640, 560], 100, 1.0), (1520, 170, 0.6), (2550, 300, 0.25)], 0.27, breath=0.14, sub=0.1, rough=0.2, shake=(17, 0.05)), 130, 6500, drive=1.3)      # a goat somewhere in it
@snd('v_jackal', 3)
def v_jackal(r, k): return out(grunt(r, k, 330, [0.8, 1.45, 0.9], [([800, 1150, 850], 170, 1.0), (2250, 280, 0.6), (3500, 420, 0.25)], 0.15, breath=0.28, sub=0.12, rough=0.35), 220, 8500, drive=1.4)      # a yip, bitten off
@snd('v_troll', 3)
def v_troll(r, k): return out(grunt(r, k, 80, [0.9, 1.15, 0.78], [([380, 520, 360], 90, 1.0), (930, 140, 0.55), (2200, 320, 0.15)], 0.34, breath=0.12, sub=0.45, rough=0.5, chest=0.6), 55, 4500, drive=1.8)      # from the bottom of a barrel
@snd('v_walrus', 3)
def v_walrus(r, k): return out(grunt(r, k, 102, [0.95, 1.1, 0.8], [([620, 420], 90, 1.0), (1040, 140, 0.5), (2500, 380, 0.2)], 0.28, breath=0.3, sub=0.3, rough=0.7, chest=0.4), 70, 5000, drive=1.7)      # a bark with bristles on it
@snd('v_lizard', 3)
def v_lizard(r, k): return out(place(grunt(r, k, 128, [1.0, 1.15, 0.85], [(1150, 260, 1.0), (2700, 500, 0.9), (4300, 800, 0.6)], 0.22, breath=0.9, sub=0.35, rough=0.6), (tick(r, 1800, 8000, 0.004) * 0.3, 0.0)), 200, 9500)      # half a hiss, half a bark
@snd('v_toad', 3)
def v_toad(r, k): return out(place(grunt(r, k, 46, [0.9, 1.15, 0.95], [([330, 640, 420], 70, 1.0), (1500, 220, 0.35), (2500, 380, 0.12)], 0.27, breath=0.08, rough=0.2, jitter=0.03, oq=0.42), (bubble(r, 380, 0.05, 0.8) * 0.3, 0.2)), 85, 5500, drive=1.5)      # a croak with an opinion
@snd('v_imp', 3)
def v_imp(r, k):
    """A cackle: three or four quick syllables, each lower."""
    n = [3, 4, 3][k]; b = [390, 430, 360][k]; parts = [(grunt(r, k + i, b * 0.9 ** i, [1.15, 0.95], [(1150, 220, 1.0), (2450, 330, 0.7), (3800, 520, 0.35)], 0.055, breath=0.3, sub=0.15, rough=0.4) * (1 - 0.15 * i), i * 0.07) for i in range(n)]
    return out(place(*parts, crackle(r, 0.24, 140, 2000, 8000, None, 0.0009) * 0.25), 260, 9000, drive=1.3)
@snd('v_bull', 3)
def v_bull(r, k): return out(grunt(r, k, 92, [0.8, 1.25, 1.05], [([420, 560, 380], 80, 1.0), (840, 120, 0.6), (2150, 320, 0.15)], 0.36, breath=0.2, sub=0.25, rough=0.45, chest=0.7), 60, 4500, drive=1.8)      # a bellow, cut short
@snd('v_ghoul', 3)
def v_ghoul(r, k): return out(grunt(r, k, 138, [0.8, 1.1, 1.25, 0.7], [([540, 760, 480], 120, 1.0), (1280, 200, 0.6), (2750, 420, 0.35)], 0.3, breath=0.55, fry=0.5, rough=0.8), 110, 7000, drive=1.4)      # dry, and pleased to see you
@snd('v_dwarf', 3)
def v_dwarf(r, k): return out(grunt(r, k, 124, [0.95, 1.2, 0.85], [([430, 620, 500], 90, 1.0), (1120, 150, 0.6), (2450, 320, 0.2)], 0.16, breath=0.16, sub=0.1, rough=0.25, chest=0.4), 80, 6000, drive=1.5)      # "hup"
@snd('v_fin', 3)
def v_fin(r, k): return out(place(grunt(r, k, 156, [0.95, 1.12, 0.9], [([450, 760, 520], 110, 1.0), (1380, 210, 0.6), (2600, 380, 0.2)], 0.25, breath=0.2, sub=0.15, rough=0.2, shake=(29, 0.03)), (bubbles(r, 0.16, 30, 350, 1300)[:N(0.2)] * 0.3, 0.05)), 120, 7000, drive=1.3)      # shouted through a mouthful of sea
@snd('v_straw', 3)
def v_straw(r, k):
    """No voice in it at all: a whisper the shape of a word, and dry stalks."""
    d = [0.28, 0.25, 0.31][k]; e = env(d, [(0, 0), (0.02, 1), (d * 0.35, 0.5), (d * 0.55, 0.9), (d, 0)], 1.2); m = np.interp(np.linspace(0, 1, N(d)), [0, 0.4, 1], [620, 1050 + 80 * k, 700])
    w = formants(white(r, d), [(m, 160, 1.0), (1950, 280, 0.8), (3300, 600, 0.6)]) * e; return out(place(norm(w, 0.8), crackle(r, d, 1300, 1100, 7000, e, 0.0012) * 0.5), 260, 9500)
@snd('v_crow', 3)
def v_crow(r, k): return out(grunt(r, k, 455, [1.05, 1.12, 0.85], [(1250, 260, 1.0), (2350, 380, 0.8), (3500, 520, 0.4)], [0.19, 0.17, 0.2][k], breath=0.35, sub=0.5, rough=0.9, jitter=0.04), 350, 8500, drive=1.6)      # a caw, all rasp
@snd('v_shroom', 3)
def v_shroom(r, k):
    """Said with the mouth shut: a hum in a soft head, ending in a puff."""
    d = 0.24; x = lp(grunt(r, k, 118, [0.9, 1.18, 0.95], [([300, 460, 330], 80, 1.0), (900, 160, 0.3)], d, breath=0.1, rough=0.15, chest=0.3), 1300); p = svf(pink(r, 0.12), np.geomspace(1500, 400, N(0.12)), 0.9, 'lp') * env(0.12, [(0, 0), (0.01, 1), (0.12, 0)], 1.6) * 0.4
    return out(place(x, (p, d * 0.75)), 75, 4500, drive=1.4)
@snd('v_centaur', 3)
def v_centaur(r, k): return out(grunt(r, k, 262, [1.1, 1.3, 1.05, 0.8], [([700, 980, 640], 140, 1.0), (1780, 240, 0.6), (2950, 420, 0.3)], 0.34, breath=0.22, sub=0.1, rough=0.3, shake=(12.5, 0.07)), 170, 7500, drive=1.4)      # a war cry with a whinny in it
@snd('v_bones', 3)
def v_bones(r, k):
    """What is left when the voice is gone: a rib cage shaken, and wind through it."""
    n = [6, 5, 7][k]; t = 0.0; parts = []
    for i in range(n): parts.append((wood(r, r.uniform(620, 1250), 0.03, 0.0004, 0.07, R_WOODBAR, 0.05) * r.uniform(0.5, 1.0), t)); t += r.uniform(0.022, 0.05)
    d = 0.27; hollow = svf(pink(r, d), np.linspace(340, 250, N(d)), 9.0) / 4.0 * swell(d, 0.35, 1.2, 1.3); return out(place(*parts, hollow), 150, 7000)
@snd('v_bug', 3)
def v_bug(r, k):
    """Plates rubbed together, very fast."""
    d = [0.2, 0.17, 0.23][k]; n = N(d); rate = np.geomspace([58, 70, 50][k], [92, 104, 80][k], n); p = np.diff(np.floor(np.cumsum(rate) / SR), prepend=0.0) * r.uniform(0.6, 1.0, n); e = env(d, [(0, 0), (0.008, 1), (d * 0.6, 0.8), (d, 0)])
    return out(sum(ping(p * e, f * [1.0, 1.08, 0.94][k], 0.007) * a for f, a in ((2300, 1.0), (3650, 0.7), (5600, 0.35))) + bp(white(r, d), 2500, 8000) * e * 0.05, 700, 10500)
@snd('v_ghost', 3)
def v_ghost(r, k):
    """Not quite a voice: a moan with nobody behind it."""
    d = [0.36, 0.32, 0.4][k]; f = contour(d, [(0, 1.0), (d * 0.4, 1.22), (d, 0.85)]) * [262, 294, 233][k]; e = swell(d, 0.4, 1.3, 1.3); x = pink(r, d)
    v = sum(svf(x, f * q, 22.0) / 22.0 * a for q, a in ((1.0, 1.0), (2.0, 0.6), (3.02, 0.35), (4.9, 0.15))) * 4.0 * e; return out(place(v, svf(white(r, d), f * 7.0, 3.0) * e * 0.08), 170, 6500, 0.18, space='hall')
