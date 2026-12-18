"""Combat, spells and the jingles: blades through air, blows that land, steel on steel, glass and bells for magic."""
from kit import *
from reg import snd
from sounds_shop import wood, board, metal, glock, marimba, bell_tone, tick, coin, creak


def glass_grain(r, f, a=1.0, t60=None):
    t60 = t60 or r.uniform(0.35, 0.8)
    return ring(mallet(r, 0.00025, noise=0.05), modes(f, R_GLASS, t60, [1, 0.3, 0.12, 0.05, 0.02], 0.9, r, 0.004, 0.0012), t60 * 1.1) * a
def shimmer(r, d, rate, lo, hi, env_=None, scale=None):
    """Magic: a cloud of tiny glass bells. With a scale, they keep to its notes so the shimmer is a chord, not a mess."""
    def mk(rr, i):
        f = (rr.choice(scale) * rr.choice([1, 2, 2, 4])) if scale is not None else lo * (hi / lo) ** rr.uniform(0, 1)
        while f > hi: f /= 2
        return glass_grain(rr, f, rr.uniform(0.2, 1.0), rr.uniform(0.15, 0.5))
    return grains(r, d, rate, mk, env_)
def breathy(r, d, freqs, q=40.0, env_=None):
    """A breathy, sung chord: noise through narrow resonances at the chord's notes and their octaves. Softer than any oscillator."""
    x = pink(r, d); y = sum(svf(x, f, q) * (1.0 / (1 + i * 0.3)) for i, f in enumerate(freqs)) / q * 4.0      # the band-pass peaks at q: take it back
    return y * (env_ if env_ is not None else 1.0)
def harp(r, f, d=1.4, t60=1.1, bright=0.55):
    return pluck(r, f, d, bright, t60, r.uniform(0.12, 0.25), [(f * 0.5 + 90, 0.05), (285, 0.06)])


# ------------------------------------------------------------------ swings
def swing(r, d, lo, hi, tone=0.12, body=0.0, cloth=0.3):
    w = whoosh(r, d, lo, hi, r.uniform(0.42, 0.55), 1.8, 2.4, 1.7, 0.22, body, tone)
    c = crackle(r, 0.06, 900, 400, 3500, swell(0.06, 0.3, 1, 1.3), 0.002) * cloth
    return place(c, (w, 0.01))

@snd('swing1', 2)
def swing1(r, k):
    """A quick cut through the air: the blade's edge whistles faintly at the fastest point."""
    return finish(swing(r, 0.17 + 0.01 * k, 420, 2600 + 200 * k, 0.12), 150, 12000, space='field', wet=0.06)

@snd('swing2', 2)
def swing2(r, k):
    return finish(swing(r, 0.15 + 0.01 * k, 520, 3100 + 200 * k, 0.1), 170, 12000, space='field', wet=0.06)

@snd('swing3', 2)
def swing3(r, k):
    """The finisher: a longer, fuller arc with the body behind it."""
    return finish(swing(r, 0.25, 300, 2200 + 150 * k, 0.15, 0.35, 0.45), 90, 12000, space='field', wet=0.07)

@snd('swing_heavy', 2)
def swing_heavy(r, k):
    """A greatsword or a big overhead: heavy air shoved aside, low and broad, the cloth of the sleeve snapping."""
    x = swing(r, 0.38, 160, 1200 + 100 * k, 0.05, 0.9, 0.6)
    return finish(x, 50, 9000, drive=1.3, space='field', wet=0.08)

@snd('dash', 2)
def dash(r, k):
    """A dodge: the boot scuffs off the ground and the body cuts through air."""
    scuff = place(friction(r, 0.07, 400, 3500, 60, adsr_exp(0.07, 0.004, 0.06)) * 0.6, crackle(r, 0.1, 1500, 1000, 6000, adsr_exp(0.1, 0.003, 0.07), 0.0008) * 0.25)
    w = whoosh(r, 0.22, 280, 1500 + 200 * k, 0.4, 1.4, 2.0, 1.6, 0.18, 0.5)
    return finish(place(scuff, (w, 0.015)), 70, 10000, space='field', wet=0.06)


# ------------------------------------------------------------------ blows
def blow(r, weight=1.0, bright=1.0):
    """A blade or a club landing on a body: the contact, the crunch, the slap, the weight."""
    click = tick(r, 2000, 9000, 0.004, 0.0006) * 0.5 * bright
    crn = place(crunch(r, 0.06, 700, 3200, 0.014) * 0.5, crackle(r, 0.05, 3000, 1500, 6000, adsr_exp(0.05, 0.001, 0.03), 0.0009) * 0.35)
    slap = crunch(r, 0.04, 250, 1300, 0.01) * 0.7
    body = thump(r, r.uniform(95, 130), 0.07, 0.005, 0.35) * weight * 0.55
    return place(click, crn, slap, body)

@snd('hit', 3, limit=6.0)
def hit(r, k):
    x = blow(r, [1.0, 0.9, 1.1][k], [1.0, 1.2, 0.85][k])
    return finish(x, 45, 11000, drive=2.2, space='field', wet=0.07)

@snd('crit', 2, limit=6.0)
def crit(r, k):
    """A critical: the blow lands harder and deeper, and steel rings off it."""
    x = place(blow(r, 1.5, 1.2), thump(r, 58 + 6 * k, 0.14, 0.01, 0.4) * 0.6,
              (metal(r, 2450 + 200 * k, 0.45, 0.00015, 0.55, R_PLATE, 0.003, 0.6) * 0.14, 0.004),
              (whoosh(r, 0.12, 1200, 5000, 0.2, 1.5, 1.5, 2.5, 0.4) * 0.2, 0.0))
    return finish(x, 40, 13000, drive=2.4, space='field', wet=0.1)

@snd('hurt', 3)
def hurt(r, k):
    """You are hit: a dull blow to the body, the breath knocked out."""
    body = place(thump(r, [92, 100, 86][k], 0.08, 0.007, 0.35) * 0.8, lp(crunch(r, 0.05, 200, 1800, 0.012), 1800) * 0.6)
    d = 0.14; breath = formants(white(r, d) * 0.4 + glottal(r, np.linspace(170, 120, N(d)), d, 0.02, 0.2) * 0.25, [(650, 120, 1.0), (1150, 160, 0.6), (2600, 300, 0.2)])
    breath *= env(d, [(0, 0), (0.012, 1), (0.05, 0.5), (d, 0)]) * 0.35
    return finish(place(body, (breath, 0.01)), 50, 7000, drive=1.8, space='field', wet=0.07)

@snd('block', 2, limit=6.0)
def block(r, k):
    """A blow taken on the guard: iron-banded wood knocked hard, a short clank."""
    x = place(tick(r, 2000, 8000, 0.004) * 0.5, board(r, 250 + 30 * k, 0.08, 0.0008, 0.2) * 0.9,
              metal(r, 880 + 80 * k, 0.16, 0.0003, 0.25, R_ANVIL, 0.002) * 0.35, thump(r, 120, 0.06, 0.004) * 0.5)
    return finish(x, 70, 11000, drive=1.8, space='field', wet=0.08)

@snd('parry', 1, limit=3.0)
def parry(r, k):
    """A parry: steel slides off steel with a bright scrape and both blades ring."""
    scrape = friction(r, 0.08, 2500, 9000, 120, swell(0.08, 0.3, 1, 1.2)) * 0.4
    ringing = place(metal(r, 1760, 1.0, 0.00012, 1.1, R_PLATE, 0.0025, 0.5) * 0.5, metal(r, 2930, 0.8, 0.00012, 0.9, R_PLATE, 0.002, 0.5) * 0.3)
    x = place(scrape, (tick(r, 3000, 12000, 0.004) * 0.6, 0.02), (ringing, 0.02), (thump(r, 140, 0.05, 0.003) * 0.4, 0.02),
              (shimmer(r, 0.4, 30, 3000, 7000, swell(0.4, 0.2, 1, 2)) * 0.06, 0.05))
    return finish(x, 120, 14000, space='field', wet=0.14)

@snd('thud', 3, limit=6.0)
def thud(r, k):
    """Something heavy meets the ground or a body: low weight, a crunch of dirt, a little debris."""
    body = place(thump(r, [72, 80, 66][k], 0.13, 0.01, 0.4) * 0.9, board(r, 120 + 10 * k, 0.07, 0.006, 0.2) * 0.4)
    dirt = place(lp(crunch(r, 0.08, 300, 2500, 0.02), 2500) * 0.5, crackle(r, 0.18, 400, 800, 4000, adsr_exp(0.18, 0.01, 0.13), 0.0015) * 0.2)
    return finish(place(body, dirt), 35, 6000, drive=1.8, space='field', wet=0.08)

@snd('boom', 2, limit=4.0)
def boom(r, k):
    """A blast or a slam: a hard crack, a deep sinking thump, the air pushed out, and stones raining back down."""
    d = 1.3; t = T(d)
    crack = crunch(r, 0.02, 800, 6000, 0.004) * 0.8
    deep = thump(r, 62 - 6 * k, 0.35, 0.02, 0.6) * 1.0
    air = lp(brown(r, d), 700) * env(d, [(0, 0), (0.01, 1), (0.25, 0.4), (1.3, 0)], 1.6) * 0.6
    debris = gravel(r, 1.0, 160, env(1.0, [(0, 0), (0.08, 0), (0.25, 1), (1.0, 0)], 1.3))
    x = place(crack, deep, air * 1.5, (debris * 0.07, 0.05))
    return finish(x, 30, 9000, drive=2.4, space='field', wet=0.15, fade=0.2)

@snd('telegraph', 2)
def telegraph(r, k):
    """Something is winding up to hit you: a quick in-breath of air with a low strain under it. You hear the danger before it lands."""
    d = 0.2; e = swell(d, 0.85, 2.4, 0.6)
    air = svf(pink(r, d), 300 + 1500 * e, 2.0) * e * 0.6
    strain = svf(white(r, d), np.linspace(110 + 20 * k, 175 + 20 * k, N(d)), 18.0) / 18.0 * e ** 1.5 * 5.0
    knock = board(r, 180, 0.04, 0.003, 0.1) * 0.4
    return finish(place(air, strain, (knock, d - 0.03)), 60, 8000, drive=1.5, space='field', wet=0.07)

@snd('glint', 2)
def glint(r, k):
    """0.94.0: the blow is about to land, block now: a bright edge of steel catching the light. Short and high, so it cuts
    through a fight without being mistaken for a hit: a tiny tick, a thin ring that rises a little, a breath of air under it."""
    f = [2640, 2960][k]
    edge = metal(r, f, 0.16, 0.00008, 0.22, R_PLATE, 0.0015, 0.7) * 0.55
    lift = metal(r, f * 1.5, 0.1, 0.00008, 0.16, R_PLATE, 0.0, 0.8) * 0.22
    air = whoosh(r, 0.09, 2500, 7000, 0.3, 1.4, 1.8, 2.2, 0.4) * 0.18
    x = place(tick(r, 4000, 12000, 0.003) * 0.5, edge, (lift, 0.035), air)
    return finish(x, 900, 13000, space='field', wet=0.05)

@snd('shoot', 3)
def shoot(r, k):
    """A shot loosed: the string thrums and the shaft tears away through the air."""
    f = [118, 132, 105][k]
    twang = pluck(r, f, 0.22, 0.8, 0.14, 0.08) * 2.2
    w = whoosh(r, 0.16, 900, 4200, 0.25, 1.6, 1.6, 2.0, 0.35, 0.0, 0.1) * 0.6
    x = place(tick(r, 1500, 7000, 0.003) * 0.4, twang, (w, 0.008))
    return finish(x, 90, 12000, space='field', wet=0.07)


# ------------------------------------------------------------------ magic
@snd('blink')
def blink(r, k):
    """A blink: air is drawn in, the body is gone with a soft pop, and a little glass settles where it was."""
    d = 0.16; e = swell(d, 0.95, 2.6, 0.5)
    inhale = svf(pink(r, d), 600 + 3500 * e, 2.5) * e * 0.5
    pop = place(thump(r, 160, 0.05, 0.004) * 0.7, crunch(r, 0.02, 2000, 9000, 0.004) * 0.3)
    sc = [1318.5, 1567.98, 1975.5, 2349.3]
    tail = shimmer(r, 0.4, 40, 1500, 6000, adsr_exp(0.4, 0.01, 0.35), sc) * 0.25
    return finish(place(inhale, (pop, d - 0.005), (tail, d)), 90, 14000, space='hall', wet=0.16)

@snd('ward')
def ward(r, k):
    """A ward raised: a glass bowl struck and set singing, with a hush of air around it."""
    strike = place(glass_grain(r, 880, 0.7, 1.4), glass_grain(r, 1318.5, 0.3, 1.0))
    d = 1.0; sing = svf(pink(r, d), 880, 120) / 120 * swell(d, 0.25, 1.2, 1.4) * 6.0 + svf(pink(r, d), 1760, 160) / 160 * swell(d, 0.3, 1.2, 1.6) * 2.5
    air = svf(pink(r, 0.35), np.linspace(800, 3000, N(0.35)), 1.2) * swell(0.35, 0.5, 1.5, 1.5) * 0.25
    return finish(place(air, (strike, 0.12), (sing, 0.12)), 150, 13000, space='hall', wet=0.2, fade=0.2)

PENTA = [523.25, 587.33, 659.25, 783.99, 880.0]
@snd('heal')
def heal(r, k):
    """Mending: soft glass notes climbing a major scale over a breathy chord that blooms and fades."""
    notes = [523.25, 659.25, 783.99, 1046.5, 1318.5, 1567.98]
    rising = place(*[(glass_grain(r, f, 0.5 + 0.08 * i, 0.9), 0.07 * i + r.uniform(0, 0.01)) for i, f in enumerate(notes)])
    d = 1.3; pad = breathy(r, d, [523.25, 659.25, 783.99, 1046.5], 70, swell(d, 0.35, 1.5, 1.6)) * 0.9
    sp = shimmer(r, 1.0, 25, 2000, 7000, swell(1.0, 0.4, 1, 2), notes) * 0.15
    return finish(place(pad, rising, (sp, 0.2)), 150, 13000, space='hall', wet=0.25, fade=0.3)

@snd('summon', 2)
def summon(r, k):
    """A creature called out of its card: a rush of air rising into a bright bloom and a low thump as it lands."""
    d = 0.5; e = swell(d, 0.9, 2.2, 0.4)
    rush = svf(pink(r, d), 300 + 3000 * e, 1.8) * e * 0.55
    chord = [392.0, 587.33, 783.99, 1174.7] if k == 0 else [440.0, 659.25, 880.0, 1318.5]
    bloom = place(*[(glass_grain(r, f * 2, 0.5, 1.2), 0.005 * i) for i, f in enumerate(chord)], breathy(r, 1.0, chord, 60, adsr_exp(1.0, 0.03, 0.8)) * 0.6)
    land = place(thump(r, 85, 0.14, 0.01, 0.4) * 0.7, crunch(r, 0.03, 600, 4000, 0.008) * 0.3)
    sp = shimmer(r, 0.7, 35, 2000, 8000, adsr_exp(0.7, 0.02, 0.6), chord) * 0.2
    return finish(place(rush, (land, d - 0.02), (bloom, d - 0.02), (sp, d)), 50, 14000, drive=1.3, space='hall', wet=0.2, fade=0.3)

@snd('infuse')
def infuse(r, k):
    """Essence poured into a card: a swirl of air circling in, glass voices gathering, and a warm bloom when it takes."""
    d = 1.2; t = T(d); e = swell(d, 0.75, 1.6, 0.7)
    swirl_f = 900 + 700 * np.sin(2 * np.pi * (2.0 + 3.0 * t) * t) * e + 1800 * e
    swirl = svf(pink(r, d), swirl_f, 3.0) * e * 1.4
    chord = [440.0, 554.37, 659.25, 880.0]
    gather = shimmer(r, d, 30, 1500, 7000, e ** 1.5, chord) * 0.5
    bloom = place(breathy(r, 1.0, chord, 70, adsr_exp(1.0, 0.04, 0.8)) * 1.2, *[(glass_grain(r, f * 2, 0.9, 1.3), 0.01 * i) for i, f in enumerate(chord)])
    low = thump(r, 110, 0.25, 0.02) * 0.5
    return finish(place(swirl, gather, (bloom, d * 0.85), (low, d * 0.85)), 70, 13000, space='hall', wet=0.22, fade=0.3)


# ------------------------------------------------------------------ jingles (short: a flourish, not a tune)
def jingle_finish(x): return finish(x, 70, 14000, space='hall', wet=0.2, fade=0.35)

@snd('level_up')
def level_up(r, k):
    """Level up: a harp runs up a chord and a glockenspiel and a bell crown it."""
    run = [392.0, 523.25, 659.25, 783.99, 1046.5]
    parts = [(harp(r, f, 1.6, 1.2) * 1.5, 0.07 * i) for i, f in enumerate(run)]
    parts += [(glock(r, 2093, 1.2, 0.0003, 1.4) * 0.35, 0.29), (glock(r, 1568, 1.0, 0.0003, 1.2) * 0.2, 0.3), (bell_tone(r, 1046.5, 1.4, 0.0004, 1.6, 0.7) * 0.25, 0.28)]
    parts += [(marimba(r, 130.81, 0.8, 0.003, 1.0) * 0.5, 0.28), (shimmer(r, 1.0, 30, 2000, 8000, adsr_exp(1.0, 0.02, 0.9), run) * 0.12, 0.3)]
    return jingle_finish(place(*parts))

@snd('win')
def win(r, k):
    """A win: a quick harp sweep up into a two-bell chord over a warm low note."""
    sweep = [261.63, 329.63, 392.0, 523.25, 659.25, 783.99, 1046.5]
    parts = [(harp(r, f, 1.8, 1.3) * (1.1 + 0.1 * i), 0.045 * i) for i, f in enumerate(sweep)]
    parts += [(bell_tone(r, 1046.5, 1.6, 0.0004, 1.8, 0.8) * 0.3, 0.33), (bell_tone(r, 1318.5, 1.5, 0.0004, 1.7, 0.8) * 0.22, 0.34),
              (glock(r, 2637, 1.0, 0.0003, 1.2) * 0.25, 0.34), (marimba(r, 130.81, 0.9, 0.003, 1.2) * 0.6, 0.33),
              (breathy(r, 1.6, [523.25, 659.25, 783.99], 80, swell(1.6, 0.2, 1.4, 1.6)) * 0.35, 0.33)]
    return jingle_finish(place(*parts))

@snd('lose')
def lose(r, k):
    """A loss: three soft notes stepping down on the marimba, the last one low and dull."""
    parts = [(marimba(r, 392.0, 0.6, 0.002, 0.9) * 0.7, 0.0), (marimba(r, 311.13, 0.6, 0.0022, 0.9) * 0.7, 0.24),
             (marimba(r, 261.63, 0.9, 0.0025, 1.2) * 0.75, 0.5), (harp(r, 130.81, 1.4, 1.0, 0.3) * 1.2, 0.5),
             (breathy(r, 1.2, [261.63, 311.13, 392.0], 70, swell(1.2, 0.2, 1.4, 1.8)) * 0.25, 0.5)]
    return jingle_finish(place(*parts))

@snd('reward')
def reward(r, k):
    """Something good: three glockenspiel notes up and a scatter of glass."""
    parts = [(glock(r, f, 0.9, 0.0003, 1.0) * a, t) for f, a, t in [(1567.98, 0.5, 0.0), (2093, 0.55, 0.075), (2637, 0.6, 0.15)]]
    parts += [(marimba(r, 523.25, 0.5, 0.0015, 0.7) * 0.4, 0.15), (shimmer(r, 0.7, 35, 2500, 9000, adsr_exp(0.7, 0.01, 0.6), [523.25, 659.25, 783.99]) * 0.15, 0.17)]
    return jingle_finish(place(*parts))

@snd('tame_ok')
def tame_ok(r, k):
    """A relic recovered: air gathers, then a bell and a harp chord ring out over a sung chord."""
    d = 0.4; e = swell(d, 0.95, 2.2, 0.4); rush = svf(pink(r, d), 500 + 3000 * e, 2.0) * e * 0.4
    chord = [293.66, 440.0, 587.33, 739.99]
    parts = [rush, (bell_tone(r, 587.33, 2.0, 0.0005, 2.0, 0.9) * 0.45, d), (glock(r, 1174.7, 1.2, 0.0003, 1.4) * 0.25, d + 0.01)]
    parts += [(harp(r, f, 1.8, 1.4) * 1.0, d + 0.03 * i) for i, f in enumerate(chord)]
    parts += [(breathy(r, 1.6, chord, 80, swell(1.6, 0.25, 1.3, 1.5)) * 0.5, d), (shimmer(r, 1.2, 30, 2000, 8000, adsr_exp(1.2, 0.02, 1.0), chord) * 0.15, d)]
    return jingle_finish(place(*parts))

@snd('tame_fail')
def tame_fail(r, k):
    """It got away: a dull double knock and a breath of air."""
    x = place(marimba(r, 220, 0.25, 0.003, 0.4) * 0.7, (marimba(r, 185, 0.3, 0.0035, 0.45) * 0.6, 0.14),
              (lp(pink(r, 0.3), 1200) * swell(0.3, 0.3, 1, 2) * 0.15, 0.1))
    return finish(x, 70, 8000, space='field', wet=0.12)
