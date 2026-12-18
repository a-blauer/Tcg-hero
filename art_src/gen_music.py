"""The soundtrack. One tune, the Tamer's Theme, runs through every track: bright on the title screen, easy in town,
slowed and turned minor at night, hammered out by brass for the bosses. Every part is written here as notes."""
import sys, numpy as np
from synthkit import *
OUT = '../assets/audio'
only = sys.argv[1:]

# The Tamer's Theme, as scale degrees (0 is the tonic) and beats. Eight bars that rise, eight that answer.
A = [(2, 1), (4, 1), (7, 2),  (6, 1), (5, 1), (2, 2),  (3, 1), (5, 1), (7, 1), (8, 1),  (8, 2), (6, 2),
     (9, 1.5), (8, .5), (7, 2),  (5, 1), (7, 1), (9, 2),  (10, 1), (9, 1), (8, 1), (6, 1),  (7, 4)]
B = [(10, 2), (9, 1), (7, 1),  (9, 2), (7, 1), (4, 1),  (8, 1), (7, 1), (5, 1), (3, 1),  (4, 3), (None, 1),
     (9, 1), (9, .5), (10, .5), (11, 2),  (10, 1), (9, 1), (7, 2),  (8, 1), (10, 1), (9, 1), (8, 1),  (7, 4)]
CH_A = [0, 5, 3, 4, 0, 5, (3, 4), 0]            # one chord a bar, by degree; a pair is two chords in one bar
CH_B = [3, 0, 1, 4, 5, 3, (1, 4), 0]

def bars_of(chords):
    out = []
    for c in chords: out.append(list(c) if isinstance(c, tuple) else [c])
    return out

def comp(s, ch, bar0, chords, style, octave=0, vel=70):
    """Lay an accompaniment under a run of bars."""
    for i, cs in enumerate(bars_of(chords)):
        span = s.beats / len(cs)
        for j, c in enumerate(cs):
            b0 = (bar0 + i) * s.beats + j * span; tones = s.chord(c, 3, octave)
            if style == 'pad': [s.note(ch, b0, span * 1.02, k, vel) for k in tones]
            elif style == 'arp8':                                              # harp: up and over in eighths
                seq = [tones[0], tones[1], tones[2], tones[1] + 12 if False else tones[0] + 12, tones[2], tones[1], tones[2], tones[1]]
                for k in range(int(span * 2)): s.note(ch, b0 + k * .5, .9, seq[k % 8], vel - (8 if k % 2 else 0))
            elif style == 'arp16':
                seq = [tones[0], tones[2], tones[1] + 12, tones[2]]
                for k in range(int(span * 4)): s.note(ch, b0 + k * .25, .3, seq[k % 4], vel - (10 if k % 4 else 0))
            elif style == 'strum':                                             # guitar: down on one, light ups after
                for k, (off, v) in enumerate([(0, 0), (1.0, -14), (1.5, -20), (2.0, -6), (3.0, -14), (3.5, -20)]):
                    if off < span:
                        for n, key in enumerate(tones + [tones[0] + 12]): s.note(ch, b0 + off + n * 0.02, .8, key, vel + v)
            elif style == 'bass': s.note(ch, b0, span * .9, s.p(c, octave), vel)
            elif style == 'bass2':
                s.note(ch, b0, .9, s.p(c, octave), vel)
                if span >= 4: s.note(ch, b0 + 2, .9, s.p(c + 4, octave), vel - 8); s.note(ch, b0 + 3.5, .4, s.p(c + 4, octave), vel - 16)
            elif style == 'pizz':
                for k in range(int(span)): s.note(ch, b0 + k, .4, tones[0] if k % 2 == 0 else tones[2], vel); s.note(ch, b0 + k + .5, .3, tones[1] + 12, vel - 18)
            elif style == 'stab8':
                for k in range(int(span * 2)): [s.note(ch, b0 + k * .5, .22, key, vel - (12 if k % 2 else 0)) for key in tones[:2]]
            elif style == 'drive16':
                for k in range(int(span * 4)): s.note(ch, b0 + k * .25, .2, tones[0] if k % 4 != 2 else tones[2], vel - (14 if k % 2 else 0))

def half(notes): return [(d, dur * 2) for d, dur in notes]

def title():
    s = Song(92, 32, 60, 'major', seed=11)
    s.voice(0, 46, 96, 40); s.voice(1, 48, 78, 64); s.voice(2, 73, 104, 70); s.voice(3, 32, 100, 64); s.voice(4, 9, 80, 90); s.voice(5, 71, 92, 50); s.voice(6, 47, 96, 64); s.voice(7, 60, 80, 58)
    for sec, (ch, mel) in enumerate([(CH_A, A), (CH_A, A), (CH_B, B), (CH_A, A)]):
        b = sec * 8
        comp(s, 0, b, ch, 'arp8', 0, 72); comp(s, 3, b, ch, 'bass2', -2, 84)
        if sec > 0: comp(s, 1, b, ch, 'pad', 0, 58 + sec * 3)
        s.line(2 if sec != 2 else 5, b * 4, mel, 1 if sec != 2 else 0, 96)
        if sec == 1: s.line(4, b * 4, mel, 2, 54)                              # glockenspiel shadows the tune the second time
        if sec == 3: s.line(7, b * 4, half(A[:11]), 0, 70); s.line(5, b * 4, [(d - 2 if d is not None else None, t) for d, t in mel], 0, 66)
        s.note(6, b * 4, 2, s.p(0, -1), 70 + sec * 8)
        if sec in (1, 3): s.note(6, b * 4 + 28, .5, s.p(4, -2), 76); s.note(6, b * 4 + 30, .5, s.p(4, -2), 84); s.note(6, b * 4 + 31, .5, s.p(4, -2), 92)
    return s.render(0.24, 1.9)

def town():
    s = Song(104, 24, 55, 'major', seed=5, swing=0.06)
    s.voice(0, 24, 100, 46); s.voice(1, 71, 100, 76); s.voice(2, 32, 104, 64); s.voice(3, 21, 60, 60); s.voice(9, 0, 74, 64, True); s.voice(4, 45, 84, 84)
    for sec, (ch, mel) in enumerate([(CH_A, A), (CH_B, B), (CH_A, A)]):
        b = sec * 8
        comp(s, 0, b, ch, 'strum', 0, 76); comp(s, 2, b, ch, 'bass2', -2, 88)
        if sec == 1: comp(s, 3, b, ch, 'pad', 0, 50)
        if sec == 2: comp(s, 4, b, ch, 'pizz', 0, 66)
        bounce = []
        for d, t in mel:                                                       # the theme with a skip in its step: long notes get a grace turn
            if d is not None and t >= 2: bounce += [(d, t - .5), (d + 1, .25), (d, .25)]
            else: bounce.append((d, t))
        s.line(1, b * 4, bounce, 1, 92)
        for k in range(8): s.drums(9, b + k, {SHAKER: 'x-x-x-x-', TAMB: '..x...x.', WOOD_L: 'x.......' if k % 2 == 0 else 'x.....x.'}, 62)
    return s.render(0.16, 1.1)

def day():
    s = Song(112, 32, 62, 'major', seed=8)
    s.voice(0, 46, 92, 44); s.voice(1, 45, 90, 80); s.voice(2, 73, 104, 64); s.voice(3, 32, 100, 64); s.voice(4, 48, 74, 64); s.voice(9, 0, 72, 64, True); s.voice(5, 12, 84, 30)
    for sec, (ch, mel) in enumerate([(CH_B, B), (CH_A, A), (CH_B, B), (CH_A, A)]):
        b = sec * 8
        comp(s, 0, b, ch, 'arp16', 0, 64); comp(s, 3, b, ch, 'bass2', -2, 86); comp(s, 1, b, ch, 'pizz', 0, 62)
        if sec >= 2: comp(s, 4, b, ch, 'pad', 0, 56)
        s.line(2 if sec % 2 == 0 else 5, b * 4, mel, 1, 94)
        if sec == 3: s.line(2, b * 4, [(d + 2 if d is not None else None, t) for d, t in mel], 1, 70)
        for k in range(8): s.drums(9, b + k, {SHAKER: 'xxxxxxxx', TOM_L: 'x.....x.', RIM: '....x...', TRI: '.......x' if k % 4 == 3 else '........'}, 60)
    return s.render(0.2, 1.5)

def night():
    s = Song(66, 16, 57, 'minor', seed=3)
    s.voice(0, 10, 88, 50); s.voice(1, 48, 66, 64); s.voice(2, 71, 86, 74); s.voice(3, 32, 84, 64); s.voice(4, 8, 70, 30)
    for sec, (ch, mel) in enumerate([(CH_A, A), (CH_B, B)]):
        b = sec * 8
        comp(s, 0, b, ch, 'arp8', 1, 60); comp(s, 1, b, ch, 'pad', 0, 50); comp(s, 3, b, ch, 'bass', -2, 70)
        thin = [(d if (i % 3 != 1 or t >= 2) else None, t) for i, (d, t) in enumerate(mel)]     # the theme half-remembered: every third short note left out
        s.line(2, b * 4, thin, 0, 74, 1.0)
        for k in range(0, 8, 2): s.note(4, (b + k) * 4 + 3, 1.5, s.p(4 + (k % 4), 2), 46)
    return s.render(0.34, 2.6)

def dungeon():
    s = Song(80, 16, 50, 'minor', seed=9)
    s.voice(0, 42, 96, 54); s.voice(1, 12, 84, 80); s.voice(2, 48, 70, 64); s.voice(3, 47, 100, 64); s.voice(4, 10, 60, 30); s.voice(5, 43, 100, 64)
    ch = [0, 0, 5, 4, 0, 0, 3, 4]
    for sec in range(2):
        b = sec * 8
        for i, c in enumerate(ch):
            b0 = (b + i) * 4
            for k in range(8): s.note(0, b0 + k * .5, .4, s.p(c if k % 4 != 3 else c + 4, -1), 78 - (14 if k % 2 else 0))
            s.note(5, b0, 3.9, s.p(c, -2), 72); [s.note(2, b0, 4, key, 46) for key in s.chord(c, 3, 0)]
        frag = A[:3] + [(None, 4)] + A[3:6] + [(None, 4)] + A[12:15] + [(None, 4)] + [(6, 1), (5, 1), (4, 2), (None, 4)]
        s.line(1, b * 4, frag, 1, 76, .7)
        if sec == 1: s.line(4, b * 4 + 2, [(d + 7 if d is not None else None, t) for d, t in frag], 1, 44)
        for k in (0, 4): s.note(3, (b + k) * 4, 2, s.p(0, -1), 86); s.note(3, (b + k) * 4 + 3.5, .5, s.p(0, -1), 60)
    return s.render(0.36, 2.8)

def boss():
    s = Song(152, 32, 52, 'minor', seed=13)
    s.voice(0, 48, 100, 44); s.voice(1, 56, 104, 70); s.voice(2, 60, 96, 56); s.voice(3, 43, 104, 64); s.voice(4, 47, 110, 64); s.voice(9, 0, 92, 64, True); s.voice(5, 45, 96, 84); s.voice(6, 61, 84, 64)
    cha = [0, 0, 5, 4, 0, 0, 3, 4]; chb = [5, 5, 3, 3, 1, 1, 4, 4]
    for sec, (ch, mel) in enumerate([(cha, A), (cha, A), (chb, B), (cha, A)]):
        b = sec * 8
        comp(s, 0, b, ch, 'drive16', 0, 80); comp(s, 5, b, ch, 'stab8', 1, 70); comp(s, 3, b, ch, 'bass', -2, 96)
        if sec != 0: s.line(1, b * 4, mel, 1, 104, .8)
        else: s.line(2, b * 4, half(mel[:11]), 0, 92)
        if sec == 3: s.line(6, b * 4, [(d - 2 if d is not None else None, t) for d, t in mel], 0, 84, .8)
        for k in range(8):
            s.drums(9, b + k, {KICK: 'x..x..x.x..x..x.', SNARE: '....X.......X...', HAT: 'x.x.x.x.x.x.x.x.'}, 84)
            if k % 4 == 3: s.drums(9, b + k, {TOM_H: '........x.x.....', TOM_L: '............x.x.', CRASH: '................'}, 90)
            if k % 4 == 0: s.note(9, (b + k) * 4, .5, CRASH, 96); s.note(4, (b + k) * 4, 1.5, s.p(0, -1), 104)
    return s.render(0.14, 1.2, 1.05)

def ring():
    s = Song(124, 24, 53, 'major', seed=21, swing=0.05)
    s.voice(0, 12, 100, 40); s.voice(1, 71, 100, 76); s.voice(2, 32, 104, 64); s.voice(3, 45, 90, 88); s.voice(9, 0, 80, 64, True); s.voice(4, 56, 84, 60)
    for sec, (ch, mel) in enumerate([(CH_B, B), (CH_A, A), (CH_B, B)]):
        b = sec * 8
        comp(s, 0, b, ch, 'stab8', 0, 74); comp(s, 2, b, ch, 'bass2', -2, 92); comp(s, 3, b, ch, 'pizz', 0, 66)
        quick = []
        for d, t in mel:                                                       # the theme played with a grin: long notes become repeated ones
            if d is not None and t >= 2: quick += [(d, .75), (d, .25), (d, t - 1)]
            else: quick.append((d, t))
        s.line(1 if sec != 1 else 4, b * 4, quick, 1 if sec != 1 else 0, 96, .8)
        for k in range(8): s.drums(9, b + k, {CLAVE: 'x..x..x...x.x...', WOOD_H: '....x.......x...', SHAKER: 'x.x.x.x.x.x.x.x.', KICK: 'x.......x.......'}, 66)
    return s.render(0.14, 1.0)

def day_warm():
    s = Song(100, 24, 52, 'phrygian', seed=17)
    s.voice(0, 24, 100, 44); s.voice(1, 75, 100, 70); s.voice(2, 32, 100, 64); s.voice(9, 0, 82, 64, True); s.voice(3, 104, 70, 84); s.voice(4, 48, 60, 64)
    cha = [0, 1, 0, 6, 0, 1, (3, 1), 0]; chb = [3, 3, 1, 0, 5, 6, (1, 6), 0]
    for sec, (ch, mel) in enumerate([(cha, A), (chb, B), (cha, A)]):
        b = sec * 8
        comp(s, 0, b, ch, 'arp8', 0, 74); comp(s, 2, b, ch, 'bass2', -2, 86)
        if sec == 1: comp(s, 4, b, ch, 'pad', 0, 48)
        s.line(1, b * 4, mel, 1, 92)
        if sec == 2: s.line(3, b * 4, half(mel[:11]), 0, 60)
        for k in range(8): s.drums(9, b + k, {CONGA_L: 'x..x....x.x.....', CONGA_H: '......x.......x.', BONGO_H: '..x..x....x..x..', TAMB: '....x.......x...'}, 68)
    return s.render(0.2, 1.4)

def day_cold():
    s = Song(84, 16, 60, 'lydian', seed=19)
    s.voice(0, 8, 96, 40); s.voice(1, 11, 92, 80); s.voice(2, 48, 72, 64); s.voice(3, 32, 86, 64); s.voice(4, 73, 84, 64); s.voice(5, 46, 80, 58)
    for sec, (ch, mel) in enumerate([(CH_B, B), (CH_A, A)]):
        b = sec * 8
        comp(s, 0, b, ch, 'arp8', 1, 62); comp(s, 2, b, ch, 'pad', 0, 54); comp(s, 3, b, ch, 'bass', -2, 74); comp(s, 5, b, ch, 'arp16', 0, 44)
        s.line(1 if sec == 0 else 4, b * 4, mel, 1, 84, 1.0)
        if sec == 1: s.line(1, b * 4 + .5, [(d, t) for d, t in mel], 2, 46, .6)   # an echo, half a beat behind
    return s.render(0.36, 2.8)

TRACKS = dict(title=title, town=town, day=day, night=night, dungeon=dungeon, boss=boss, ring=ring, day_warm=day_warm, day_cold=day_cold)
for name, fn in TRACKS.items():
    if only and name not in only: continue
    x = fn(); save_ogg(f'{OUT}/music_{name}.ogg', x, 4)
    print('%-9s %5.1f s  peak %.2f  rms %.3f  seam %.4f' % (name, len(x) / SR, np.abs(x).max(), np.sqrt((x ** 2).mean()), float(np.abs(x[0] - x[-1]).max())))
