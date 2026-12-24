"""1.12.0: the new weapons: bows, throwing axes, hand cannons, staffs and wands."""
from kit import *
from reg import snd
from sounds_shop import wood, board, metal, glock, tick, creak
from sounds_fight import swing, shimmer, breathy, glass_grain
from sounds_shop import bubbles


@snd('bow', 3)
def bow(r, k):
    """An arrow loosed: the string slaps back and hums low in the wood, the feathers hiss away. Softer and lower than the crossbow's snap."""
    f = [92, 101, 84][k]
    hum = pluck(r, f, 0.3, 0.45, 0.2, 0.12, [(210, 0.07), (430, 0.04)]) * 2.0; slap = place(tick(r, 900, 5000, 0.003) * 0.35, board(r, 260, 0.05, 0.003, 0.2) * 0.5)
    hiss = whoosh(r, 0.2, 1500, 5200, 0.2, 1.3, 1.4, 2.4, 0.5) * 0.5
    return finish(place(slap, hum, (hiss, 0.012)), 70, 11000, space='field', wet=0.08)

@snd('draw', 2)
def draw(r, k):
    """The bow bends: a dry creak that tightens as it goes, and the string's faint strain."""
    d = 0.42; e = env(d, [(0, 0), (0.06, 0.6), (0.34, 1.0), (0.42, 0)], 1.2)
    c = friction(r, d, 260 + 40 * k, 1500, 26, e) * 0.7; s = svf(white(r, d), np.linspace(300, 520, N(d)), 22.0) / 22.0 * e ** 2 * 3.0
    return finish(place(c, s), 140, 6500, space='field', wet=0.05)

@snd('throw', 3)
def throw(r, k):
    """An axe sent spinning: a sleeve's snap, then the head chopping the air, each turn a little further off."""
    w = swing(r, 0.13, 380, 2300, 0.06, 0.3, 0.5); n = 4; out = [w]
    for i in range(n): out.append((whoosh(r, 0.075, 500, 2100 - 150 * i + 120 * k, 0.5, 1.8, 2.0, 1.8, 0.2) * (0.75 - 0.15 * i), 0.09 + i * 0.07))
    return finish(place(*out), 110, 9000, space='field', wet=0.07)

@snd('catch', 2)
def catch(r, k):
    """The haft slaps home into the palm."""
    p = place(crunch(r, 0.02, 400, 3200, 0.006) * 0.6, thump(r, 170 + 15 * k, 0.05, 0.004, 0.3) * 0.8, (board(r, 330 + 40 * k, 0.05, 0.003, 0.15) * 0.6, 0.004), (metal(r, 1900 + 200 * k, 0.05, 0.0002, 0.1) * 0.1, 0.006))
    return finish(p, 90, 7000, space='field', wet=0.05)

@snd('cannon', 3, limit=5.0)
def cannon(r, k):
    """A hand cannon: the pan flashes, the charge cracks, the barrel rings and smoke rolls out. Short, so it can be heard again and again."""
    flash = crackle(r, 0.03, 1600, 2500, 9000, adsr_exp(0.03, 0.001, 0.02), 0.0006) * 0.35
    crack = place(crunch(r, 0.025, 700, 7000, 0.006) * 1.1, thump(r, 88 - 6 * k, 0.2, 0.01, 0.55) * 1.1)
    air = lp(brown(r, 0.55), 900) * env(0.55, [(0, 0), (0.006, 1), (0.12, 0.35), (0.55, 0)], 1.6) * 0.9
    barrel = metal(r, 410 + 30 * k, 0.16, 0.0006, 0.2) * 0.14
    return finish(place(flash, (crack, 0.022), (air, 0.022), (barrel, 0.03)), 38, 9500, drive=2.2, space='field', wet=0.13, fade=0.08)

@snd('ram', 2)
def ram(r, k):
    """Shot and wad rammed home: a scrape down the barrel and a knock at the bottom, then the lock clicks back."""
    s = friction(r, 0.13, 500, 2600, 45, swell(0.13, 0.6, 1.4, 1.0)) * 0.35; knock = place(board(r, 210 + 20 * k, 0.06, 0.004, 0.2) * 0.8, thump(r, 130, 0.05, 0.004, 0.2) * 0.5)
    click = place(tick(r, 2000, 9000, 0.002) * 0.5, metal(r, 2300 + 150 * k, 0.05, 0.0002, 0.08) * 0.2)
    return finish(place(s, (knock, 0.12), (click, 0.27)), 100, 8000, space='field', wet=0.05)

@snd('cast', 3)
def cast(r, k):
    """A bolt of magic leaves the staff: a breath drawn in and let go, a soft body under it and a little glass on top."""
    sc = [[587.3, 880.0, 1174.7], [659.3, 987.8, 1318.5], [523.3, 784.0, 1046.5]][k]
    push = whoosh(r, 0.2, 260, 1700, 0.3, 1.3, 1.8, 1.8, 0.2, 0.35); body = thump(r, 150 + 12 * k, 0.09, 0.008, 0.45) * 0.6
    voice = breathy(r, 0.26, [f / 2 for f in sc], 24.0, adsr_exp(0.26, 0.012, 0.16)) * 0.5; top = shimmer(r, 0.22, 55, 1400, 6000, adsr_exp(0.22, 0.004, 0.16), sc) * 0.22
    return finish(place(push, body, voice, (top, 0.02)), 90, 11000, space='hall', wet=0.12)

@snd('spark', 3)
def spark(r, k):
    """A wand's spark: small and quick, a pinch of glass and a flick of air."""
    f = [1760.0, 1975.5, 2349.3][k]
    g = glass_grain(r, f, 0.55, 0.13); g2 = glass_grain(r, f * 1.5, 0.22, 0.1); fl = whoosh(r, 0.1, 1400, 5200, 0.25, 1.5, 1.4, 2.0, 0.35) * 0.55
    return finish(place(tick(r, 2500, 9000, 0.002) * 0.25, fl, g * 0.5, (g2 * 0.5, 0.018)), 300, 12000, space='hall', wet=0.1)

@snd('burst', 2, limit=4.0)
def burst_(r, k):
    """Magic lets go all at once: a round soft blast with a shower of glass after it, not a gunpowder boom."""
    sc = [523.3, 659.3, 784.0, 987.8]
    deep = thump(r, 92 - 8 * k, 0.24, 0.016, 0.5); air = whoosh(r, 0.4, 200, 2600, 0.12, 1.1, 1.2, 2.2, 0.3, 0.5) * 0.9; v = breathy(r, 0.5, sc, 16.0, adsr_exp(0.5, 0.006, 0.3)) * 0.55
    fall = shimmer(r, 0.6, 60, 1200, 6500, env(0.6, [(0, 0), (0.05, 1), (0.6, 0)], 1.6), sc) * 0.28
    return finish(place(deep, air, v, (fall, 0.04)), 45, 11000, drive=1.4, space='hall', wet=0.16, fade=0.1)

@snd('ray', 2)
def ray(r, k):
    """A beam: a bright chord struck at once and held for a moment, with the air burning round it."""
    sc = [440.0 * (1 + 0.122 * k), 659.3 * (1 + 0.122 * k), 987.8 * (1 + 0.122 * k), 1318.5 * (1 + 0.122 * k)]
    v = breathy(r, 0.42, sc, 60.0, env(0.42, [(0, 0), (0.008, 1), (0.22, 0.6), (0.42, 0)], 1.4)) * 0.9; hiss = bp(white(r, 0.36), 2500, 8000) * env(0.36, [(0, 0), (0.005, 1), (0.36, 0)], 2.0) * 0.12
    hit = place(tick(r, 1500, 9000, 0.003) * 0.4, thump(r, 190, 0.08, 0.004, 0.4) * 0.6)
    return finish(place(hit, v, hiss), 100, 12000, drive=1.3, space='hall', wet=0.14, fade=0.06)

@snd('goo', 3, limit=4.0)
def goo(r, k):
    """1.13.2: a great weight of jelly slapping down on the ground: a deep thud with no ring to it, a broad wet slap, then the gulp and bubble of it settling."""
    f = [62, 56, 68][k]; d = 0.34
    push = thump(r, f, 0.26, 0.012, 0.6) * 1.1; slap = crackle(r, 0.12, 1800, 500, 3800, adsr_exp(0.12, 0.004, 0.08), 0.0012) * 0.55
    e = env(d, [(0, 0), (0.02, 1), (0.14, 0.5), (d, 0)], 1.4); body = svf(pink(r, d), np.linspace(900, 240, N(d)), 3.0) * e * 0.8
    gulp = bubble(r, 150 + 20 * k, 0.16, 0.9, 1.0) * 0.8; after = bubbles(r, 0.32, 9, 180, 700) * 0.4
    return finish(place(push, (slap, 0.004), body, (gulp, 0.09), (after, 0.12)), 40, 7000, drive=1.3, space='field', wet=0.08, fade=0.06)
