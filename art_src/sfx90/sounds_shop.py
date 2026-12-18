"""The interface, the shop floor and the work stations: wood, paper, brass, coins, ink and water."""
from kit import *
from reg import snd


# ------------------------------------------------------------------ shared pieces
def wood(r, f0, t60=0.08, hard=0.0006, d=0.2, ratios=R_WOODBAR, spread=0.03, damp=1.1, amps=None):
    """A knock on a piece of hardwood."""
    return ring(mallet(r, hard, noise=0.2), modes(f0, ratios, t60, amps, damp, r, spread), d)
def board(r, f0, t60=0.12, hard=0.0015, d=0.3):
    """A knock on a board, a box, a table: crowded low partials that die quickly."""
    return ring(mallet(r, hard, noise=0.3), modes(f0, R_WOODPLANK, t60, [1, .8, .7, .5, .4, .3, .22, .15], 0.9, r, 0.05), d)
def metal(r, f0, t60=0.4, hard=0.0002, d=0.6, ratios=R_PLATE, pairs=0.002, damp=0.5, amps=None):
    return ring(mallet(r, hard, noise=0.1), modes(f0, ratios, t60, amps, damp, r, 0.01, pairs), d)
def coin(r, f0, vel=1.0, d=0.5):
    """One coin striking another: a thin disc, bright and crowded, with its partials beating."""
    ml = modes(f0, R_PLATE, r.uniform(0.25, 0.45), [1, .9, .5, .8, .6, .5, .4, .35, .3, .25, .2, .15], 0.45, r, 0.015, 0.0025)
    x = place(ring(mallet(r, 0.00012, noise=0.3), ml, d), burst(r, 0.003, 4000, 14000, 0.0004) * 0.4)
    return x * vel
def tick(r, lo=2500, hi=9000, d=0.004, decay=0.0006): return burst(r, d, lo, hi, decay)
def paper(r, d, density=1400, lo=700, hi=7500, peak=0.35):
    e = swell(d, peak, 1.4, 1.3)
    x = crackle(r, d, density, lo, hi, e, 0.0012) * 1.0
    x += bp(pink(r, d), 1200, 6000) * e ** 1.6 * 0.08                    # the sheet's own sliding hiss
    return x
def bell_tone(r, f, t60=1.0, hard=0.0003, d=1.2, bright=1.0):
    amps = [0.35, 1.0, 0.45, 0.3, 0.6 * bright, 0.25 * bright, 0.2 * bright, 0.18 * bright, 0.1 * bright, 0.06 * bright]
    return ring(mallet(r, hard, noise=0.05), modes(f, R_BELL, t60, amps, 0.35, r, 0.003, 0.0015), d)
def glock(r, f, t60=0.9, hard=0.0004, d=1.0):
    return ring(mallet(r, hard, noise=0.05), modes(f, R_GLOCK, t60, [1, 0.28, 0.12, 0.05], 0.9, r, 0.002, 0.0008), d)
def marimba(r, f, t60=0.5, hard=0.0012, d=0.8):
    """A wooden bar over its tube: the bar's tuned partials, plus the tube answering the fundamental."""
    bar = ring(mallet(r, hard, noise=0.1), modes(f, R_MARIMBA, t60, [1, 0.35, 0.08], 1.6, r, 0.002), d)
    return bar + reson(bar, f, t60 * 1.3) * 0.5
def creak(r, d, rate0, rate1, f_body=(380, 900, 1700), t60=0.03, env_=None):
    """A hinge or a wooden joint under strain: stick-slip pulses at a wandering rate, each ringing the wood."""
    n = N(d); wob = lp(r.standard_normal(n), 6); wob /= np.abs(wob).max() + 1e-9
    rate = np.geomspace(rate0, rate1, n) * np.exp(wob * 0.45)                 # the rate wanders: friction never holds steady
    ph = np.cumsum(rate) / SR; pulses = np.diff(np.floor(ph), prepend=0.0) * r.uniform(0.5, 1.0, n)
    e = env_ if env_ is not None else swell(d, 0.5, 1, 1)
    x = sum(ping(pulses * e, f, t60) * (1.0 / (1 + i * 0.4)) for i, f in enumerate(f_body)); return x / (np.abs(x).max() + 1e-9)


# ------------------------------------------------------------------ interface
@snd('ui_click', 3)
def ui_click(r, k):
    f0 = [1620, 1760, 1540][k] * r.uniform(0.98, 1.02)
    body = wood(r, f0, 0.045, 0.00035, 0.07, spread=0.04, amps=[1, .45, .25, .1, .05])
    tock = board(r, 360 + 30 * k, 0.035, 0.0012, 0.07) * 0.35
    x = place(body, tock, tick(r, 3000, 10000, 0.003, 0.0004) * 0.25)
    return finish(x, 180, 12000, space='booth', wet=0.08, fade=0.01)

@snd('ui_hover', 2)
def ui_hover(r, k):
    x = crackle(r, 0.035, 900, 2000, 9000, swell(0.035, 0.3, 1, 1.4), 0.0008) * 0.6
    x = place(x, wood(r, 2300 + 200 * k, 0.02, 0.0005, 0.04) * 0.25)
    return finish(x, 600, 11000, space='booth', wet=0.05, fade=0.01)

@snd('ui_open', 2)
def ui_open(r, k):
    """A ledger opened: the cover lifts off the pages with a breath of air and settles open on the desk."""
    d = 0.17 + 0.02 * k
    slide = bp(pink(r, d), 900, 5000) * swell(d, 0.65, 1.6, 2.0) * 0.25 + paper(r, d, 900, 1500, 8000, 0.7) * 0.35
    flap = place(board(r, 210 + 20 * k, 0.05, 0.004, 0.15) * 0.55, lp(white(r, 0.06), 700) * adsr_exp(0.06, 0.004, 0.04) * 0.3)
    x = place(slide, (flap, d - 0.02), (paper(r, 0.08, 700, 2000, 7000, 0.2) * 0.2, d))
    return finish(x, 90, 11000, space='booth', wet=0.12)

@snd('ui_close', 2)
def ui_close(r, k):
    """The ledger shut: pages fall together and the cover meets them with a soft clap of air."""
    d = 0.12 + 0.02 * k
    fall = paper(r, d, 1100, 1200, 7000, 0.8) * 0.35 + bp(pink(r, d), 500, 3000) * swell(d, 0.85, 2.2, 1.0) * 0.3
    clap = place(board(r, 170 + 15 * k, 0.04, 0.003, 0.12) * 0.7, lp(white(r, 0.05), 900) * adsr_exp(0.05, 0.002, 0.03) * 0.5)
    x = place(fall, (clap, d - 0.01))
    return finish(x, 80, 10000, space='booth', wet=0.12)

@snd('confirm', 2)
def confirm(r, k):
    """Done, and done right: a wooden click and a small brass bell struck twice, a fourth apart, with its partials beating."""
    f1 = [1318.5, 1396.9][k]; f2 = f1 * 4 / 3
    x = place(wood(r, 1500, 0.04, 0.0004, 0.06) * 0.5,
              (bell_tone(r, f1, 0.4, 0.0003, 0.5, 1.2) * 0.5, 0.005), (bell_tone(r, f2, 0.55, 0.0003, 0.6, 1.2) * 0.65, 0.075))
    return finish(x, 300, 13000, space='booth', wet=0.15)

@snd('error', 2)
def error(r, k):
    """Not like that: two muffled knocks on a wooden box, the second lower. No buzzer."""
    f = [205, 190][k]
    a = board(r, f, 0.07, 0.003, 0.18); b = board(r, f * 0.84, 0.08, 0.0035, 0.2)
    x = place(a, (b * 0.85, 0.085 + 0.01 * k))
    return finish(x, 70, 3500, space='booth', wet=0.1)

@snd('coin', 3)
def coin_(r, k):
    """A small handful of coins: two to four of them meet, each a thin ringing disc, then settle."""
    hits = [3, 4, 2][k]; t = 0.0; parts = []
    for i in range(hits):
        parts.append((coin(r, r.uniform(2700, 4300), (0.95 if i == 0 else r.uniform(0.35, 0.8)), 0.5), t)); t += r.uniform(0.025, 0.07)
    parts.append((board(r, 380, 0.03, 0.002, 0.08) * 0.25, 0.0))       # the palm or the counter under them
    return finish(place(*parts), 400, 15000, space='shop', wet=0.1)

@snd('till')
def till(r, k):
    """The till: the drawer runs out on its wooden runners and knocks open, coins shift in their trays, the little bell rings."""
    slide = friction(r, 0.2, 250, 2200, 45, swell(0.2, 0.6, 1.2, 0.8)) * 0.35 + creak(r, 0.2, 60, 120, (420, 980), 0.02) * 0.2
    stop = board(r, 150, 0.12, 0.003, 0.3)
    coins = [(coin(r, r.uniform(2800, 4600), r.uniform(0.3, 0.7), 0.5), 0.21 + r.uniform(0, 0.12)) for _ in range(5)]
    ding = bell_tone(r, 2093, 0.9, 0.0003, 1.0, 0.8) * 0.45
    x = place(slide, (stop, 0.19), *coins, (ding, 0.24))
    return finish(x, 80, 14000, space='shop', wet=0.16)

@snd('bell')
def bell_(r, k):
    """The bell over the shop door: struck by the door, then its clapper bouncing on the spring, each strike softer."""
    times = [0.0, 0.105, 0.19, 0.255, 0.31]; vel = [1.0, 0.55, 0.38, 0.22, 0.12]
    parts = [(bell_tone(r, 1568 * r.uniform(0.999, 1.001), 1.1, 0.00025, 1.4) * v, t) for t, v in zip(times, vel)]
    spring = crackle(r, 0.35, 400, 3000, 9000, swell(0.35, 0.1, 1, 2), 0.0006) * 0.05
    return finish(place(*parts, spring), 300, 14000, space='shop', wet=0.18)

@snd('pickup', 2, limit=4.0)
def pickup(r, k):
    """Something taken in hand: a rustle of sleeve, the object knocks against the fingers and comes up."""
    d = 0.12
    cloth = crackle(r, d, 600, 500, 4000, swell(d, 0.3, 1, 1.5), 0.002) * 0.5
    knock = board(r, 430 + 60 * k, 0.04, 0.0015, 0.12) * 0.6
    lift = bp(pink(r, 0.12), 400, 2500) * swell(0.12, 0.7, 1.5, 2) * 0.15
    return finish(place(cloth, (knock, 0.03), (lift, 0.02)), 120, 10000, space='shop', wet=0.08)

@snd('place', 2, limit=5.0)
def place_(r, k):
    """Something set down on a wooden floor or shelf: the thud, a small rock as it settles, a little dust."""
    f = [135, 150][k]
    first = place(board(r, f, 0.1, 0.004, 0.35), thump(r, 80 + 10 * k, 0.09, 0.006, 0.3) * 0.6)
    settle = board(r, f * 1.3, 0.06, 0.003, 0.2) * 0.35
    dust = crackle(r, 0.15, 500, 1500, 6000, adsr_exp(0.15, 0.005, 0.1), 0.0008) * 0.12
    return finish(place(first, (settle, 0.045 + 0.01 * k), (dust, 0.01)), 50, 9000, space='shop', wet=0.15)

@snd('grab', 3)
def grab(r, k):
    """Fingers closing on a tool or a sheet: a soft tick and a brush of skin."""
    x = place(board(r, 560 + 90 * k, 0.025, 0.0012, 0.06) * 0.7, crackle(r, 0.04, 800, 1000, 5000, swell(0.04, 0.2, 1, 1.5), 0.001) * 0.35)
    return finish(x, 200, 9000, space='booth', wet=0.06, fade=0.01)

@snd('fumble', 2)
def fumble(r, k):
    """It slipped: a wooden piece knocks, tips and knocks again, unevenly."""
    t = 0.0; parts = []
    for i in range(3):
        parts.append((board(r, r.uniform(260, 380), 0.05, 0.002, 0.15) * [1.0, 0.65, 0.4][i], t)); t += [0.07, 0.05][i] if i < 2 else 0
    parts.append(crackle(r, 0.18, 500, 600, 4000, swell(0.18, 0.2, 1, 1.4), 0.0015) * 0.15)
    return finish(place(*parts), 90, 7000, space='shop', wet=0.1)

@snd('clack', 3, limit=6.0)
def clack(r, k):
    """Two pieces of hardwood meeting hard: a lever set, a stop dropped, a clamp shut."""
    f = [980, 1080, 900][k] * r.uniform(0.97, 1.03)
    x = place(wood(r, f, 0.06, 0.0002, 0.12, amps=[1, .5, .3, .15, .08]), board(r, 300 + 40 * k, 0.04, 0.001, 0.1) * 0.5, tick(r, 2500, 9000) * 0.35)
    return finish(x, 150, 12000, space='shop', wet=0.08)

@snd('card', 3)
def card(r, k):
    """A playing card: snapped off the stack and slid across the table."""
    snap = place(tick(r, 2500, 11000, 0.005, 0.0007), wood(r, 2600 + 300 * k, 0.012, 0.0003, 0.03) * 0.3)
    d = 0.07 + 0.015 * k; slide = bp(pink(r, d), 2500, 9000) * swell(d, 0.25, 1, 1.3) * 0.25 + crackle(r, d, 1500, 3000, 10000, swell(d, 0.3, 1, 1.4), 0.0006) * 0.2
    return finish(place(snap, (slide, 0.004)), 600, 15000, space='booth', wet=0.06, fade=0.012)

@snd('paper', 3)
def paper_(r, k):
    """A sheet taken up, laid down, smoothed: many tiny snaps and the sheet's own hiss."""
    d = [0.17, 0.2, 0.24][k]
    x = paper(r, d, 1300 + 200 * k, 600 + 100 * k, 7500, [0.3, 0.45, 0.25][k])
    return finish(x, 300, 12000, space='shop', wet=0.08)

@snd('seal', 2, limit=6.0)
def seal(r, k):
    """The pack sealer: foil gathered and crimped, the hot bar comes down, and a breath of steam."""
    foil = crackle(r, 0.12, 4000, 2500, 12000, swell(0.12, 0.4, 1, 1.2), 0.0005) * 0.5
    bar = place(board(r, 160, 0.08, 0.003, 0.25), metal(r, 1250, 0.15, 0.0006, 0.3, R_ANVIL) * 0.12)
    steam = hp(white(r, 0.3), 3000) * adsr_exp(0.3, 0.02, 0.22) * 0.06
    return finish(place(foil, (bar, 0.11), (steam, 0.13)), 80, 13000, space='shop', wet=0.12)

@snd('press', 2)
def press(r, k):
    """The press gives its impression: the screw creaks round, the platen comes down on paper and type, iron and oak answer."""
    turn = creak(r, 0.16, 70, 150, (330, 760, 1500), 0.025) * 0.35 + friction(r, 0.16, 300, 2000, 40, swell(0.16, 0.5, 1, 1)) * 0.1
    down = place(board(r, 108 + 8 * k, 0.16, 0.004, 0.45), thump(r, 62, 0.12, 0.008, 0.4) * 0.7)
    iron = metal(r, 820, 0.35, 0.0005, 0.5, R_ANVIL, 0.002) * 0.08
    crush = crackle(r, 0.06, 2000, 1500, 7000, adsr_exp(0.06, 0.002, 0.05), 0.001) * 0.25
    x = place(turn, (down, 0.15), (iron, 0.15), (crush, 0.15))
    return finish(x, 40, 9000, drive=1.4, space='shop', wet=0.16)

@snd('ratchet', 3, limit=6.0)
def ratchet(r, k):
    """One tooth of a ratchet: the pawl drops off a steel tooth."""
    f = [2300, 2480, 2150][k]
    x = place(metal(r, f, 0.035, 0.00015, 0.06, R_PLATE, 0.0) * 0.6, board(r, 650 + 30 * k, 0.025, 0.0008, 0.05) * 0.5, tick(r, 3000, 12000, 0.003) * 0.4)
    return finish(x, 300, 14000, space='booth', wet=0.05, fade=0.008)

@snd('snip', 3)
def snip(r, k):
    """A blade through a stack of paper, stopping on the bed."""
    d = 0.07 + 0.01 * k
    cut = svf(pink(r, d), np.geomspace(2200 + 300 * k, 7000, N(d)), 2.2) * swell(d, 0.6, 1.4, 1.2) * 0.7
    fibre = crackle(r, d, 2500, 2500, 10000, swell(d, 0.6, 1, 1), 0.0005) * 0.4
    stop = place(metal(r, 1450 + 120 * k, 0.05, 0.0003, 0.1, R_PLATE, 0.0) * 0.3, board(r, 380, 0.05, 0.0015, 0.1) * 0.6)
    return finish(place(cut, fibre, (stop, d - 0.005)), 200, 14000, space='shop', wet=0.08)

@snd('grind', 3)
def grind(r, k):
    """Stone on stone: a muller pushed once across the slab, grit cracking under it."""
    d = 0.15 + 0.015 * k; e = swell(d, 0.45, 1.2, 1.0)
    rub = friction(r, d, 280, 2600 + 200 * k, 55, e) * 0.5
    grit = grains(r, d, 350, lambda rr, i: ring(mallet(rr, 0.0002), modes(rr.uniform(1800, 5000), R_STONE, 0.008, None, 1.0, rr, 0.05), 0.02) * rr.uniform(0.2, 1), e)
    low = lp(brown(r, d), 220) * e * 0.25
    return finish(place(rub, grit[:N(d) + N(0.02)] * 0.25, low), 70, 9000, space='shop', wet=0.08)

def bubbles(r, d, count, lo, hi, env_=None):
    n = N(d); x = np.zeros(n + N(0.15))
    for i in range(count):
        f = lo * (hi / lo) ** r.uniform(0, 1); at = int((r.uniform(0, 1) ** 1.2) * (n - 1))
        b = bubble(r, f, None, r.uniform(0.15, 0.45), r.uniform(0.25, 1.0) * (env_[at] if env_ is not None else 1)); x[at:at + len(b)] += b
    return x

@snd('water', 3)
def water(r, k):
    """A mould dipped in the vat, a pail rocked: a wash of water and the bubbles it leaves."""
    d = 0.3 + 0.04 * k; e = swell(d, 0.25, 1.4, 1.3)
    wash = bp(pink(r, d), 300, 2500) * e * 0.35 + crackle(r, d, 1800, 1500, 7000, e, 0.0009) * 0.2
    bub = bubbles(r, d, 14 + 4 * k, 280, 1600, e) * 0.5
    return finish(place(wash, bub), 120, 9000, space='shop', wet=0.12)

@snd('plop', 3)
def plop(r, k):
    """Something dropped into liquid: the plip of the cavity closing, a little splash, a few bubbles after."""
    f = [330, 280, 390][k]
    plip = bubble(r, f, 0.09, 1.1, 1.0)
    splash = crackle(r, 0.08, 2500, 1500, 8000, adsr_exp(0.08, 0.003, 0.06), 0.0008) * 0.35
    after = bubbles(r, 0.18, 5, 500, 1500) * 0.3
    return finish(place((splash, 0.0), (plip, 0.006), (after, 0.05)), 120, 10000, space='shop', wet=0.12)

@snd('pour', 2)
def pour(r, k):
    """A measure poured into a vessel: the stream, its bubbles, and the vessel's note rising as it fills."""
    d = 0.6; e = env(d, [(0, 0), (0.05, 1), (0.42, 0.85), (0.6, 0)])
    stream = bp(pink(r, d), 500, 3200) * e * 0.3
    fill = svf(white(r, d), np.linspace(420 + 40 * k, 700 + 40 * k, N(d)), 9.0) * e * 0.25
    bub = bubbles(r, d, 40, 300, 1400, e) * 0.45
    return finish(place(stream, fill, bub), 120, 9000, space='shop', wet=0.12)

@snd('bellows', 2)
def bellows(r, k):
    """The bellows pushed: leather creaks, air rushes out of the nozzle, the fire answers with a low roar."""
    d = 0.6; air_e = env(d, [(0, 0), (0.05, 0.6), (0.14, 1.0), (0.32, 0.4), (0.6, 0)], 1.3)
    air = svf(pink(r, d), 500 + 1400 * air_e, 1.3) * air_e * 0.6 + hp(white(r, d), 3500) * air_e ** 2 * 0.08
    leather = creak(r, 0.18, 45, 90, (240, 520), 0.03) * 0.25
    fire_e = env(d, [(0, 0), (0.08, 0), (0.18, 1.0), (0.6, 0)], 1.5)
    fire = lp(brown(r, d), 320) * fire_e * 0.7 + crackle(r, d, 120, 1500, 6000, fire_e, 0.0006) * 0.4
    return finish(place(leather, air, fire), 45, 9000, space='shop', wet=0.12)

@snd('anvil', 3)
def anvil(r, k):
    """The hammer on the anvil: a hard bright ring over the iron's weight, then the hammer's small bounce."""
    f = [1150, 1090, 1210][k] * r.uniform(0.99, 1.01)
    strike = place(metal(r, f, 0.9, 0.00018, 1.0, R_ANVIL, 0.0015, 0.6, [1, .8, .6, .7, .5, .4, .3, .25, .2]), thump(r, 150, 0.06, 0.004, 0.2) * 0.5, tick(r, 3000, 12000, 0.004) * 0.5)
    bounce = metal(r, f, 0.5, 0.00025, 0.6, R_ANVIL, 0.0015, 0.6) * 0.25
    return finish(place(strike, (bounce, 0.1 + 0.015 * k)), 90, 13000, drive=1.3, space='shop', wet=0.14)

@snd('build', 2, limit=4.0)
def build(r, k):
    """Three hammer blows on a nail into a board: each one sinks it a little and the board answers lower."""
    parts = []
    for i, t in enumerate([0.0, 0.15, 0.29]):
        f = (240 - 12 * i) * r.uniform(0.97, 1.03)
        hit = place(board(r, f, 0.12, 0.0012, 0.3), metal(r, 3100 - 200 * i, 0.06, 0.00015, 0.1, R_PLATE, 0.0) * 0.18, tick(r, 2000, 9000) * 0.3)
        parts.append((hit * [0.85, 0.95, 1.0][i], t + r.uniform(-0.01, 0.01)))
    return finish(place(*parts), 60, 11000, space='shop', wet=0.14)

@snd('chest')
def chest(r, k):
    """A chest found and opened: the hasp clicks, the old hinge groans, the lid falls back, and something inside glints."""
    hasp = place(metal(r, 2100, 0.06, 0.0002, 0.1, R_PLATE, 0.0) * 0.5, board(r, 400, 0.03, 0.001, 0.08) * 0.4)
    hinge = creak(r, 0.45, 110, 260, (520, 1180, 2300), 0.02, swell(0.45, 0.55, 1.2, 1)) * 0.4
    lid = place(board(r, 120, 0.14, 0.006, 0.4), thump(r, 75, 0.1, 0.008, 0.3) * 0.5)
    glint = place(*[(glock(r, f, 0.6, 0.0003, 0.7) * a, t) for f, a, t in [(2349, 0.25, 0.0), (3136, 0.2, 0.07), (3951, 0.15, 0.13)]])
    x = place(hasp, (hinge, 0.08), (lid, 0.53), (glint, 0.6))
    return finish(x, 60, 12000, space='field', wet=0.12)

@snd('equip', 2)
def equip(r, k):
    """Gear put on: leather drawn tight, a buckle closes."""
    d = 0.18; lea = place(crackle(r, d, 900, 300, 3000, swell(d, 0.4, 1.2, 1.2), 0.0025) * 1.2, creak(r, d, 50, 100, (300, 700), 0.02) * 0.25)
    buckle = place(metal(r, 3000 + 300 * k, 0.12, 0.00015, 0.2, R_PLATE, 0.002) * 0.2, metal(r, 4200, 0.06, 0.0002, 0.1, R_PLATE, 0.0) * 0.12)
    return finish(place(lea, (buckle, 0.15)), 120, 12000, space='shop', wet=0.08)

@snd('blimp')
def blimp(r, k):
    """The blimp casts off: the engine catches and climbs, the propeller beats the air faster, ropes creak, wind picks up."""
    d = 3.0; t = T(d); n = N(d)
    rpm = 6 + 9 * (1 - np.exp(-t / 1.1))                                   # blade passes a second
    ph = np.cumsum(rpm) / SR; beat = 0.2 + 0.8 * np.cos(2 * np.pi * ph) ** 8      # each blade chops the air
    up = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.7)
    prop = bp(pink(r, d), 90, 900) * beat * up * 0.6
    eng_rate = 14 + 18 * (1 - np.exp(-t / 0.9)); eph = np.cumsum(eng_rate) / SR
    pulses = np.diff(np.floor(eph), prepend=0.0) * (0.6 + 0.4 * r.uniform(0, 1, n))
    engine = norm(ping(pulses, 72, 0.08) + ping(pulses, 160, 0.05) * 0.5 + ping(pulses, 410, 0.02) * 0.3) * up * 0.7
    wind = svf(pink(r, d), 300 + 500 * np.minimum(1, t / 2.2), 0.9) * np.minimum(1, t / 2.0) ** 1.5 * np.minimum(1, (d - t) / 0.7) * 0.35
    rope = creak(r, 0.5, 20, 45, (260, 640, 1300), 0.03) * 0.3
    x = place(prop, engine, wind, (rope, 0.25), (creak(r, 0.4, 25, 40, (300, 700), 0.03) * 0.2, 1.4))
    return finish(x, 35, 8000, space='field', wet=0.1, fade=0.4)


# ------------------------------------------------------------------ finishing a piece of work, and the beats inside it
@snd('work_rough')
def work_rough(r, k):
    """Finished, but rough: one dull knock on a wooden block. Done, no fanfare."""
    x = place(board(r, 196, 0.1, 0.004, 0.3) * 0.8, marimba(r, 196, 0.15, 0.004, 0.3) * 0.5)
    return finish(x, 60, 6000, space='shop', wet=0.15)

@snd('work_good')
def work_good(r, k):
    """Finished well: one warm marimba note, with the tube under it."""
    x = place(marimba(r, 523.25, 0.55, 0.0015, 0.7), wood(r, 1046, 0.04, 0.0005, 0.06) * 0.1)
    return finish(x, 90, 10000, space='shop', wet=0.16)

@snd('work_great')
def work_great(r, k):
    """Finished beautifully: the marimba note, a glockenspiel an octave and a fifth above it, and a breath of shimmer."""
    x = place(marimba(r, 659.25, 0.6, 0.0012, 0.8), (glock(r, 1975.5, 0.8, 0.0003, 0.9) * 0.4, 0.008),
              (glock(r, 2637, 0.6, 0.0003, 0.7) * 0.2, 0.05), (crackle(r, 0.4, 300, 5000, 13000, swell(0.4, 0.2, 1, 2), 0.0004) * 0.05, 0.04))
    return finish(x, 120, 14000, space='hall', wet=0.12)

@snd('beat_good')
def beat_good(r, k):
    """A step done well enough: a light mallet on a wood block, bright and short."""
    x = place(marimba(r, 783.99, 0.25, 0.001, 0.35), wood(r, 1600, 0.03, 0.0004, 0.05) * 0.15)
    return finish(x, 150, 11000, space='shop', wet=0.1)

@snd('beat_perfect')
def beat_perfect(r, k):
    """A step done perfectly: a glockenspiel note doubled by the marimba an octave down."""
    x = place(marimba(r, 1046.5, 0.35, 0.0009, 0.45) * 0.6, glock(r, 2093, 0.7, 0.00035, 0.6) * 0.6)
    return finish(x, 200, 14000, space='shop', wet=0.14)
