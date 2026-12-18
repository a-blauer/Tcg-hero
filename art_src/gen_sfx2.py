# 0.90.0: superseded. Every effect is now made from scratch by art_src/sfx90/render.py; running this file would put the old sounds back.
"""The second pass over the sound effects (0.41). Run after gen_sfx.py and gen_work_notes.py; it replaces the weaker
effects and adds the ones the shop was missing. Then run mix_audio.py, which measures every file and writes the mix sheet.

    cd art_src && python3 gen_sfx.py && python3 gen_work_notes.py && python3 gen_sfx2.py && python3 mix_audio.py

The palette: a card shop in a fantasy town. Paper, ink, water, wood, brass and glass; small bells; animals with throats.
Nothing here is a bare beep or a swept sawtooth: struck things are built from the partials of what they are made of (sfxkit.modal),
paper and leaves from many small snaps, water from bubbles, friction from stick and slip, voices from a throat and a mouth.
A name ending _2, _3... is another take of the same effect: the game picks one at random each time, so nothing repeats exactly.
"""
import sys, numpy as np
from sfxkit import *
from synthkit import RIM, KICK
OUT = '../assets/audio'; only = sys.argv[1:]; S = {}
def out(name, x, lp=12000.0): S[name] = filt(np.asarray(x, dtype=np.float64), None, lp)
def inst(preset, notes, d, tail=0.5): return oneshot(preset, notes, d, tail=tail)
def drum(key, d=0.4, vel=100): return oneshot(0, [(key, 0, 0.2, vel)], d, drums=True, tail=0.0)
def chime(f, d, decay, amp=1.0, k=None): return modal(f, d, CHIME, decay, k.rs if k else None, 0.003) * amp

# ================================================================ the stations: paper, water, ink, wood, iron
k = Kit(21)
out('grab', mix(modal(480, 0.06, WOOD, 85) * 0.6, tick(k, 1300, 0.01, 0.4), filt(k.noise(0.045), 200, 900) * ad(0.045, 0.003, 70) * 0.5), 2600)
for i, d in enumerate([0.15, 0.19, 0.23]):                           # a sheet of paper taken up, laid down, wiped
    out('paper' + ('' if i == 0 else '_%d' % (i + 1)), crinkle(k, d, 650 + 120 * i, 2000, 7600, hump(d, 0.25 + 0.08 * i, 1.1)) * 0.8 + filt(k.noise(d), 900, 4200) * hump(d, 0.35, 1.6) * 0.4, 9500)
for i in range(3):                                                   # a mould dipped, a vat rocked, a tap running: bubbles and a little wash
    d = 0.26 + 0.03 * i; out('water' + ('' if i == 0 else '_%d' % (i + 1)), room(bubbles(k, d, 13 + 3 * i, 300, 1500) * 0.9 + filt(k.noise(d), 250, 1900) * hump(d, 0.2, 1.4) * 0.35, 0.08, 0.3, 0.12), 4200)
out('plop', room(mix(tone(250, 540, 0.085) * ad(0.085, 0.004, 32) * 0.9, bubbles(k, 0.07, 3, 380, 700) * 0.6, (filt(k.noise(0.11), 1200, 5000) * ad(0.11, 0.012, 30) * 0.22, 0.015), (bubbles(k, 0.12, 4, 700, 1600) * 0.3, 0.06)), 0.08, 0.3, 0.12), 6000)
for i in range(3):                                                   # stone on stone, a muller on the slab, rollers: one short pass
    d = 0.14 + 0.02 * i; out('grind' + ('' if i == 0 else '_%d' % (i + 1)), scrape(k, d, 330, 2300 + 200 * i, 55) + filt(k.noise(d), 90, 300) * hump(d, 0.4, 1.0) * 0.45, 5000)
for i, f in enumerate([2250, 2480, 2060]):                           # one tooth of a ratchet, a crank passing its pawl
    out('ratchet' + ('' if i == 0 else '_%d' % (i + 1)), mix(modal(f, 0.05, PLATE, 120, k.rs, 0.02) * 0.55, tick(k, 3800, 0.006, 0.9), modal(690 + 40 * i, 0.04, WOOD, 110) * 0.55), 9000)
out('press', room(mix(thump(118, 52, 0.26, 14) * 1.1, modal(188, 0.2, WOOD, 28) * 0.6, tick(k, 1800, 0.012, 0.6), (crinkle(k, 0.1, 500, 1500, 5200) * 0.22, 0.02), (modal(2600, 0.08, PLATE, 70, k.rs, 0.02) * 0.1, 0.03)), 0.12, 0.35, 0.2), 8000)
for i in range(2):                                                   # a blade through a stack of paper, stopping on the bed
    out('snip' + ('' if i == 0 else '_%d' % (i + 1)), mix(sweep_bp(k.noise(0.075), 2300 + 300 * i, 6800, 2.5) * hump(0.075, 0.6, 1.5) * 0.9, crinkle(k, 0.06, 1200, 3000, 8000) * 0.3,
        (mix(modal(1500 + 120 * i, 0.05, PLATE, 110, k.rs, 0.02) * 0.35, modal(380, 0.07, WOOD, 70) * 0.7, tick(k, 2600, 0.006, 0.8), thump(150, 80, 0.06, 40) * 0.5), 0.068)), 10000)
out('clack', mix(modal(430, 0.09, WOOD, 55) * 0.9, modal(2100, 0.06, PLATE, 90, k.rs, 0.02) * 0.22, tick(k, 2500, 0.008, 0.7), thump(160, 90, 0.06, 40) * 0.4), 8000)
out('fumble', mix(modal(300, 0.09, WOOD, 60), (modal(236, 0.12, WOOD, 48) * 0.85, 0.09), tick(k, 900, 0.01, 0.3)), 2200)
out('seal', room(mix(crinkle(k, 0.14, 800, 2000, 8000, hump(0.14, 0.2, 1.0)) * 0.55, (mix(thump(140, 70, 0.14, 22) * 0.9, modal(520, 0.1, WOOD, 50) * 0.4, tick(k, 2000, 0.008, 0.6)), 0.1), (chime(2637, 0.4, 9, 0.16, k), 0.17)), 0.1, 0.35, 0.2), 10000)
out('card', mix(tick(k, 3400, 0.008, 1.0), crinkle(k, 0.05, 1500, 2500, 9000, hump(0.05, 0.1, 1.5)) * 0.55, modal(900, 0.03, WOOD, 150) * 0.25), 10000)
for i in range(3):                                                   # leaves, a bush, cloth
    out('rustle' + ('' if i == 0 else '_%d' % (i + 1)), crinkle(k, 0.22 + 0.02 * i, 520 + 60 * i, 1500, 6200, hump(0.22 + 0.02 * i, 0.3 + 0.07 * i, 1.0)), 8000)
tt = t_(0.44); env = np.minimum(1, tt / 0.05) * np.exp(-tt * 4.5)
out('pour', room(bubbles(k, 0.44, 30, 240, 1150, env=env) * 0.9 + filt(k.noise(0.44), 400, 3000) * env * 0.3 + tone(300, 190, 0.44) * env * 0.12, 0.08, 0.3, 0.15), 5000)

# ================================================================ the shop floor
k = Kit(33)
out('place', room(mix(modal(170, 0.16, WOOD, 32), thump(120, 70, 0.1, 30) * 0.6, tick(k, 1500, 0.01, 0.5), (modal(212, 0.08, WOOD, 50) * 0.3, 0.07)), 0.1, 0.35, 0.18), 6000)
def tap(f, a): return mix(modal(f, 0.09, WOOD, 45) * 0.8, modal(2900, 0.03, PLATE, 160, k.rs, 0.02) * 0.18, tick(k, 3000, 0.006, 0.8), thump(150, 80, 0.07, 35) * 0.5) * a
out('build', room(mix(tap(330, 0.8), (tap(318, 1.0), 0.13), (tap(342, 0.9), 0.255)), 0.1, 0.35, 0.18), 9000)       # three hammer taps on a board
out('equip', mix(crinkle(k, 0.2, 400, 700, 3500, hump(0.2, 0.4, 1.2)) * 0.9, (mix(modal(3100, 0.07, PLATE, 80, k.rs, 0.02) * 0.28, tick(k, 4000, 0.005, 0.5)), 0.14)), 8000)   # leather, then a buckle
out('confirm', cut(inst(12, [(79, 0, 0.1, 78), (84, 0.07, 0.2, 90)], 0.35), 0.42))
out('reward', room(mix(inst(46, [(72, 0, 0.3, 84), (76, 0.07, 0.3, 88), (79, 0.14, 0.4, 92), (84, 0.21, 0.6, 100)], 0.8), inst(9, [(96, 0.21, 0.3, 84)], 0.8) * 0.45), 0.2, 0.9, 0.5))
def strike(f, a): return mix(modal(f, 0.5, PLATE, 9, k.rs, 0.01) * 0.7, modal(f * 2.5, 0.3, PLATE, 16, k.rs, 0.01) * 0.22, tick(k, 4500, 0.006, 1.0), thump(170, 90, 0.08, 35) * 0.6) * a
out('anvil', room(mix(strike(1180, 1.0), (strike(1180, 0.32), 0.115)), 0.14, 0.5, 0.3), 10000)                     # a hammer on the anvil, and its bounce
def ding(f, d, a): return mix(modal(f, d, BELL, 5.5, None, 0.0, 0.002, 0.8) * a, tick(k, 5000, 0.004, 0.5 * a))
out('bell', room(mix(ding(1975, 0.9, 1.0), (ding(1975, 0.8, 0.65), 0.13)), 0.15, 0.6, 0.4), 9500)                   # the bell over the shop door
def clink(f, a): return mix(modal(f, 0.25, PLATE, 22, k.rs, 0.02) * 0.6, modal(f * 1.53, 0.2, PLATE, 30, k.rs, 0.02) * 0.3, tick(k, 5000, 0.004, 0.6)) * a
for i, (f1, f2) in enumerate([(3600, 4150), (3400, 3950)]):
    out('coin' + ('' if i == 0 else '_%d' % (i + 1)), mix(clink(f1, 0.9), (clink(f2, 1.0), 0.07), (cut(inst(9, [(100, 0, 0.15, 72)], 0.3), 0.3) * 0.22, 0.07)), 8000)
out('till', room(mix(modal(210, 0.12, WOOD, 35) * 0.7, thump(130, 75, 0.08, 30) * 0.4, (clink(4300, 0.7), 0.05), (clink(3800, 0.6), 0.11), (clink(4900, 0.8), 0.2), (modal(2640, 0.6, BELL, 7, None, 0.0, 0.002, 0.8) * 0.3, 0.17)), 0.12, 0.5, 0.35), 10000)
creak = voice(k, 0.2, 170, 255, [(700, 4, 1.0), (1800, 5, 0.5)], breath=0.05, rough=0.5, env=hump(0.2, 0.5, 1.0)) * 0.35 + scrape(k, 0.2, 500, 1800, 25) * 0.3
out('chest', room(mix((modal(2400, 0.05, PLATE, 90, k.rs, 0.02) * 0.3, 0.0), (creak, 0.03), (mix(modal(150, 0.18, WOOD, 25), thump(100, 55, 0.15, 20) * 0.7), 0.22), (chime(3136, 0.5, 7, 0.18, k), 0.3), (chime(3951, 0.5, 8, 0.13, k), 0.36)), 0.14, 0.6, 0.35), 10000)

# ================================================================ magic: air and glass
k = Kit(45)
out('blink', room(mix(whoosh(k, 0.3, 600, 5200, 0.2, 0.7, 0.15) * 0.8, (chime(2093, 0.4, 9, 0.15, k) + chime(3136, 0.4, 10, 0.1, k), 0.18)), 0.15, 0.6, 0.3), 9500)
tt = t_(0.7); out('ward', room((chime(784, 0.7, 5, 1.0, k) + chime(1175, 0.7, 5.5, 0.7, k) + chime(1568, 0.7, 6, 0.4, k)) * np.minimum(1, tt / 0.03) + np.pad(filt(k.noise(0.3), 2500, 6500) * hump(0.3, 0.2, 2.0) * 0.12, (0, len(tt) - n_(0.3))), 0.2, 0.8, 0.4), 9500)

# ================================================================ bodies: feet, cloth, blows
k = Kit(57)
for i in range(4):
    out('step' + ('' if i == 0 else '_%d' % (i + 1)), mix(filt(k.noise(0.06), 120, 850 + 60 * i) * ad(0.06, 0.004, 55), thump(105 - 5 * i, 68, 0.05, 55) * 0.5, crinkle(k, 0.05, 600, 1500, 5000) * 0.12), 5000)
out('dash', mix(whoosh(k, 0.24, 1800, 420, 0.6, 0.25, 0.12), filt(k.noise(0.1), 150, 600) * ad(0.1, 0.01, 25) * 0.5), 8000)
out('swing1', whoosh(k, 0.17, 700, 2600), 8500); out('swing2', whoosh(k, 0.16, 900, 3000, 0, 0.4), 8500)
out('swing3', whoosh(k, 0.24, 420, 3400, 0.5, 0.55), 8500); out('swing_heavy', whoosh(k, 0.36, 240, 2200, 0.9, 0.6), 8500)
def blow(weight=1.0, bright=1.0):
    click = filt(k.noise(0.006), 2500) * np.linspace(1, 0, n_(0.006)) * 0.9
    body = tone(190 / weight, 58 / weight, 0.11 * weight) * ad(0.11 * weight, 0.002, 26 / weight)
    crunch = filt(k.noise(0.08 * weight), 700, 3600 * bright) * ad(0.08 * weight, 0.001, 38 / weight) * 0.8
    return mix(click, body * 1.1, crunch)
out('hit_2', mix(blow(0.92, 1.1), (cut(drum(RIM, 0.1, 64), 0.08) * 0.5, 0.0)), 9000); out('hit_3', mix(blow(1.1, 0.9), (cut(drum(RIM, 0.1, 74), 0.08) * 0.45, 0.0)), 9000)
out('hurt', mix(thump(150, 62, 0.16, 18), filt(k.noise(0.07), 300, 1800) * ad(0.07, 0.002, 40) * 0.7, tick(k, 1500, 0.01, 0.5), voice(k, 0.14, 210, 130, [(650, 3, 1.0), (1100, 4, 0.5)], breath=0.3, rough=0.2, env=ad(0.14, 0.01, 16)) * 0.35), 6000)

# ================================================================ creatures: a throat and a mouth
k = Kit(69)
out('c_hurt', mix(voice(k, 0.1, 520, 340, [(900, 3, 1.0), (2100, 4, 0.6)], breath=0.25, rough=0.25, env=ad(0.1, 0.006, 24)) * 0.8, filt(k.noise(0.04), 700, 3500) * ad(0.04, 0.001, 60) * 0.5, thump(200, 110, 0.05, 45) * 0.4), 7000)
out('c_die', room(mix(filt(k.noise(0.3), 200, 2600) * ad(0.3, 0.012, 11) * 0.9, thump(130, 55, 0.18, 16) * 0.6, voice(k, 0.26, 460, 150, [(800, 3, 1.0), (1900, 4, 0.5)], breath=0.3, rough=0.3, env=ad(0.26, 0.01, 10)) * 0.45,
    (chime(3520, 0.3, 12, 0.11, k), 0.08), (chime(2960, 0.3, 12, 0.1, k), 0.14), (chime(2349, 0.35, 11, 0.09, k), 0.2)), 0.12, 0.5, 0.25), 9000)
out('cry_growl', mix(voice(k, 0.38, 105, 82, [(450, 3, 1.0), (1100, 4, 0.5), (2300, 5, 0.2)], breath=0.25, rough=0.5, env=hump(0.38, 0.25, 1.1)), tone(60, 48, 0.38) * hump(0.38, 0.3) * 0.3), 5000)
def chirp(f0, f1, d, a=1.0):
    t = t_(d); return (tone(f0, f1, d) + 0.3 * tone(f0 * 2, f1 * 2, d)) * hump(d, 0.3) * (0.7 + 0.3 * np.sin(2 * np.pi * 55 * t)) * a
out('cry_chirp', mix(chirp(2500, 3700, 0.05), (chirp(2900, 4100, 0.06), 0.085), (chirp(2600, 3300, 0.045, 0.6), 0.175)), 8000)
tt = t_(0.42); out('cry_hiss', filt(k.noise(0.42), 3000, 7500) * hump(0.42, 0.18, 1.2) * (0.75 + 0.25 * np.sin(2 * np.pi * 23 * tt)) + voice(k, 0.42, 90, 80, [(1500, 2, 0.3)], breath=1.0, rough=0.6) * 0.25, 9000)
out('cry_bloop', room(mix((tone(240, 560, 0.09) + 0.2 * tone(480, 1120, 0.09)) * hump(0.09, 0.6, 1.2), ((tone(320, 700, 0.07) + 0.2 * tone(640, 1400, 0.07)) * hump(0.07, 0.6, 1.2) * 0.8, 0.12), bubbles(k, 0.2, 5, 300, 900) * 0.4), 0.08, 0.3, 0.1), 2800)
tt = t_(0.6); out('cry_rumble', scrape(k, 0.6, 60, 400, 14, hump(0.6, 0.3, 1.0)) * 1.2 + tone(56, 42, 0.6) * hump(0.6, 0.3) * 0.8 * (1.0 + 0.3 * np.sin(2 * np.pi * 9 * tt)) + np.pad(filt(k.noise(0.3), 300, 900) * hump(0.3, 0.2, 2.0) * 0.2, (0, len(tt) - n_(0.3))), 3000)
out('cry_squeak', voice(k, 0.14, 1300, 2100, [(1800, 3, 1.0), (3200, 4, 0.5)], breath=0.1, rough=0.05, env=hump(0.14, 0.3, 1.2), curve=0.7), 8000)

# ================================================================ the blimp: a propeller, the air, and the departure bell
k = Kit(81); D = 2.6; tt = t_(D)
prop = filt(k.noise(D), 80, 500) * (0.55 + 0.45 * np.sin(2 * np.pi * 14 * tt)) ** 2 * hump(D, 0.3, 0.8) * 0.9 + tone(58, 58, D) * (0.6 + 0.4 * np.sin(2 * np.pi * 14 * tt)) * hump(D, 0.3, 0.8) * 0.5
out('blimp', room(mix(prop, filt(k.noise(D), 300, 1600) * hump(D, 0.5, 1.2) * 0.2, (inst(14, [(72, 0, 0.5, 96), (79, 0.3, 0.8, 100)], 1.4) * 0.5, 0.05)), 0.2, 1.2, 0.6), 9000)

# ================================================================ kept from the first pass, with the top taken off
# These were fine as sounds but sat very high (most of their energy above 6 kHz), which is what tires the ear when a sound comes round often.
import subprocess
POLISH = [('parry', 9500.0), ('shoot', 7500.0), ('crit', 8500.0), ('hit', 8000.0), ('summon', 9000.0), ('infuse', 9000.0), ('work_rough', 3500.0), ('beat_perfect', 9000.0)]
subprocess.run(['python3', 'gen_sfx.py'] + [n for n, _ in POLISH if n != 'work_rough'], check=True, capture_output=True)      # start from the first pass's own render every time, so running this twice does not filter twice
subprocess.run(['python3', 'gen_work_notes.py'], check=True, capture_output=True)
for name, lp in POLISH:
    if name in S: continue
    S[name] = filt(read_wav(f'{OUT}/{name}.wav'), None, lp, 3)
for name, x in S.items():
    if only and name not in only: continue
    write_wav(f'{OUT}/{name}.wav', fade(x, 0.01))
print(len(S), 'effects written:', ' '.join(sorted(S)))
