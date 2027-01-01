"""The second region: the Drowned Shore, the Black Fen and the Glowcap Deep."""
from score import Song, THEME, REPLY, JIG, JIG2

def shore():
    """The Drowned Shore: a boat song in six-eight for recorder and guitar, and a ship on the bottom in B minor."""
    s = Song('shore', 198, 6, 'D', 'major', seed=37, T=2.5, dark=1.05, wet=1.1)
    s.band('rec fl gtr psp vib cel hn db cb vc va v2 v1 kit kit2 kit3 clar hp', gtr=-6.5, hp=-8)
    ca = 'D | Bm | G | A | Bm | D/F# | A7 | D | D | D/F# | G | A | Bm | D/A | A7 | D'      # the Theme as a jig, and its reply
    A = s.steps(JIG + ' | ' + JIG2, 'd4')
    i = s.part('D | G/D | D | A7sus4 | D | G/D | D | A7', 'intro'); s.pick('gtr', i, 'B 2 3 b 3 2', rate=1, vel=56); s.hit('kit3', 'sea', i.at, 60); s.hit('kit3', 'sea', i.bar(5), 56); s.mel('vib', i.bar(4), 'r:3 a4:1 d5 f#5 | g5:6 | r:3 f#5:1 d5 a4 | c#5:6', 52, lead=False)
    def roll(p, v=0, full=False):
        s.pick('gtr', p, 'B 2 3 b 4 3', rate=1, vel=58 + v); s.bass('db', p, 'R:3 5:2 a:1', 68 + v); s.drum(('kit2', 'seeds_d'), p, 'x.oxoo', 48 + v)
        if full: s.drum(('kit', 'frame_low'), p, 'x..x.o | x..o.x', 54 + v); s.drum(('kit3', 'tamb'), p, '..x..x', 42 + v)
    a = s.part(ca, 'A'); n = s.mel('rec', a.at, A, 80, ends=a.end); roll(a); s.answer('vib', n, 'a4', 'f#5', 'u u u', rate=1, vel=50, least=5)
    a2 = s.part(ca, 'A2'); n = s.mel('fl', a2.at, A, 80, up=12, ends=a2.end); s.under('rec', n, vel=68, gap=(3, 9)); roll(a2, 2, True); s.pad(['vc', 'va', 'v2'], a2, 'd3', 'd5', 42); s.answer('psp', n, 'a4', 'a5', 'u u u', rate=1, vel=52, least=5)
    # ---- B: the flute, always the same little wave: long, short, long
    b = s.part('G | D/F# | Em7 | A7 | G | D/F# | Em7 A7 | D | G | D/F# | Em7 | F#7 | Bm | G | A7 | D', 'B')
    B1 = 'b4:2 c#5:1 d5:3 | f#5:2 e5:1 d5:3, | e5:2 f#5:1 g5:3 | e5:5 r:1 | b4:2 c#5:1 d5:3 | f#5:2 e5:1 d5:3, | e5:2 d5:1 c#5:3 | d5:5 r:1'
    B2 = 'b5:2 a5:1 g5:3 | a5:2 g5:1 f#5:3, | g5:2 f#5:1 e5:3 | f#5:5 r:1 | d5:2 e5:1 f#5:3 | g5:2 f#5:1 d5:3, | e5:2 d5:1 c#5:3 | d5:5 r:1'
    n = s.mel('fl', b.at, B1 + ' | ' + B2, 82, ends=b.end); s.tenor('cel', b, 'd3', 'd4', 62, rate=3); roll(b, 2, True); s.pad(['va', 'v2'], b, 'a3', 'd5', 42)
    # ---- the ship on the bottom
    s.key('B', 'minor'); k = s.part('Bm | Bm | G | G | D | D | F#m | F#m | Em | Em | Bm/D | Bm/D | C#m7b5 | C#m7b5 | F#7 | F#7 | G | A | D | Bm | Em7 | F#7 | Bm | Bm', 'C')
    C = '''d4:6 | c#4:3 b3:3, | b3:6 | a3:3 g3:3, | f#3:6 | a3:3 d4:3, | c#4:6 | a3:5 r:1 | b3:6 | g3:3 b3:3, | d4:6 | c#4:3 b3:3, | e4:6 | c#4:3 b3:3, | a#3:6 | c#4:5 r:1 |
           b3:3 d4:3 | e4:6, | f#4:3 d4:3 | b3:6, | g4:3 e4:3 | c#4:3 a#3:3, | b3:6~ | b3:5 r:1'''
    n = s.mel('cel', k.at, C, 84, ends=k.end); s.arp('hp', k, '0 2 3 4 3 2', 1, 'b2', 'd5', 52); s.bass('cb', k, 'R:6', 58); s.pad(['va', 'v2', 'v1'], k, 'f#4', 'f#5', 42); s.hit('kit3', 'sea', k.at, 58); s.hit('kit3', 'sea', k.bar(8), 58); s.hit('kit3', 'sea', k.bar(16), 58); s.answer('fl', n, 'f#5', 'd6', 'u u', rate=2, vel=50, least=5.5, every=2, skip=3); s.drum(('kit', 'frame_low'), k.sub(8, 24), 'x.....', 50)
    q = s.part('D | G/D | D | A7sus4', 'between'); s.pick('gtr', q, 'B 2 3 b 3 2', rate=1, vel=56); s.mel('vib', q.at, 'r:3 a4:1 d5 f#5 | g5:6 | r:3 f#5:1 d5 a4 | d5:3 c#5:3', 52, lead=False)
    # ---- D: sun on the water, in G
    s.key('G', 'major'); d = s.part('G | Em | C | D | G/B | Em | Am7 | D7 | G | Em | C | G/B | Am7 | C | D7sus4 | A7', 'D')
    D = '''d5:3 d5:2 e5:1 | g5:3 e5:3, | e5:3 e5:2 d5:1 | d5:5 r:1 | d5:3 d5:2 e5:1 | g5:3 b5:3, | a5:2 g5:1 e5:3 | f#5:5 r:1 |
           d5:3 d5:2 e5:1 | g5:3 e5:3, | e5:3 e5:2 d5:1 | d5:5 r:1 | c5:2 d5:1 e5:3 | g5:2 f#5:1 e5:3, | d5:3 g5:3 | e5:5 r:1'''
    s.mel('clar', d.at, D, 80, ends=d.end); s.arp('psp', d, '0 2 1 3 2 1', 1, 'b4', 'd6', 52, bass=False); s.arp('hp', d, '0 2 4 5 4 2', 1, 'd3', 'g5', 50); s.bass('db', d, 'R:3 5:3', 64); s.pad(['vc', 'va', 'v2'], d, 'd3', 'b4', 44); s.drum(('kit2', 'seeds_d'), d, 'x.oxoo', 46); s.tenor('hn', d.sub(8, 16), 'g3', 'g4', 60, rate=3)
    s.key('D', 'major'); a3 = s.part(ca, 'A3'); n = s.mel('rec', a3.at, A, 86, ends=a3.end); s.mel('fl', a3.at, A, 72, up=12, lead=False); s.under('clar', n, vel=64, gap=(3, 9)); roll(a3, 4, True); s.pad(['vc', 'va', 'v2', 'v1'], a3, 'd3', 'd5', 48); s.answer('psp', n, 'a4', 'a5', 'u u u', rate=1, vel=52, least=5)
    b2 = s.part('G | D/F# | Em7 | F#7 | Bm | G | A7 | D', 'B2'); n = s.mel('fl', b2.at, B2, 84, ends=b2.end); s.under('clar', n, vel=66); s.tenor('hn', b2, 'a3', 'f#4', 60, rate=6); roll(b2, 2, True); s.pad(['vc', 'va', 'v2'], b2, 'd3', 'd5', 46)
    o = s.part('G | D/F# | Em7 | A7 | D | G/D | D | D', 'out'); s.pick('gtr', o.sub(0, 7), 'B 2 3 b 3 2', rate=1, vel=54); s.mel('rec', o.at, 'b4:2 c#5:1 d5:3 | a4:5 r:1 | g4:2 a4:1 b4:3 | c#5:2 b4:1 a4:3, | d5:6~ | d5:5 r:1 | r:6 | r:6', 66, lead=False); s.bass('db', o.sub(0, 5), 'R:6', 58); s.hit('kit3', 'sea', o.bar(4), 60); s.mel('vib', o.bar(5), 'r:3 b4:1 d5 g5 | f#5:6 | r:6', 50, lead=False); s.slow(o.bar(4), o.bar(7), .86); s.tempo(o.bar(7), 198)
    for p, db in ((i, -2), (a, -.7), (a2, .3), (b, .5), (k, -.8), (q, -2.5), (d, -.3), (a3, 1.3), (b2, 1), (o, -1.5)): s.level(p.at, db); s.level(p.end - .5, db)
    return s

def fen():
    """The Black Fen: something large is breathing under the reeds, and it isn't unfriendly. Bassoon and marimba."""
    s = Song('fen', 78, 4, 'D', 'minor', seed=41, T=2.6, dark=1.2, wet=1.1, swing=.05)
    s.band('bn clar fl mar z3 z2 db cb vc va v2 v1 kit kit2 kit3 vib gl cel hn bal hp', bn=0, mar=-7, kit=-10, hn=-.5)
    ca = 'Dm | Bb | Gm7 | Am7 | Dm | Gm7 | C | Bb | Gm | Dm/F | Em7b5 | Am7 | Bb | Gm7 | Am7 | Dm'      # the Theme, with a breath after every thought
    slow = '3:1 5 8:2 | 7:1 6 3 r | 4:1 6 8 9 | 9:2 7:1 r | 10:1.5 9:.5 8:2 | 6:1 8 10 r | 11:1 10 9 7 | 8:3 r:1'; A = s.steps(slow + ' | ' + REPLY, 'd3')
    def bog(p, v=0, full=False):
        s.arp('mar', p, '. 2 . 3 . 1 2 .', .5, 'd4', 'd5', 60 + v, bass=False); s.bass('db', p, 'R:1.5 R:1 5:1.5', 72 + v); s.drum(('kit', 'log_l'), p, 'x.....x. | x..x....', 54 + v); s.drum(('kit2', 'shake_d'), p, '..x...x.', 48 + v)
        if full: s.drum(('kit', 'conga_l'), p, '...x..xo', 50 + v); s.drum(('kit3', 'guiro'), p, '........ | ....x...', 40 + v)
    i = s.part('Dm | Dm | Dm | A7sus4 A7', 'intro'); bog(i); s.mel('gl', i.at, 'r:2 a5:2 | r:2 d6:2 | r:2 f6:1 d6 | r:4', 44, lead=False); s.mel('cb', i.at, 'd2:8 | d2:4 | a1:4'.replace('d2:8 |', 'd2:4 | d2:4 |'), 50, lead=False)
    a = s.part(ca, 'A'); n = s.mel('bn', a.at, A, 84, ends=a.end); bog(a); s.pad(['vc', 'va'], a.sub(8, 16), 'd3', 'd4', 40); s.answer('clar', n, 'd4', 'a4', 'u u', rate=.5, vel=54, least=2.9)
    a2 = s.part('Dm | Bb | Gm7 | Am7 | Dm | Gm7 | A7 | Dm', 'A2'); n = s.mel('clar', a2.at, s.steps('3:1 5 8:2 | 7:1 6 3 r | 4:1 6 8 9 | 9:2 7:1 r | 10:1.5 9:.5 8:2 | 6:1 8 10 r | 11:1 10 9 7# | 8:3 r:1', 'd4'), 82, ends=a2.end); s.tenor('bn', a2, 'd3', 'd4', 66); bog(a2, 2, True); s.pad(['vc', 'va', 'v2'], a2, 'd3', 'd5', 44)
    # ---- B: the lanterns move
    b = s.part('Gm7 | C7 | F | Bb | Em7b5 | A7 | Dm | D7/F# | Gm7 | C7 | F | Bb | Em7b5 | A7 | Bb | A7sus4 A7', 'B')
    B = '''d5:2 c5:1 bb4 | c5:3 r:1 | c5:2 bb4:1 a4 | bb4:3 r:1 | bb4:2 a4:1 g4 | a4:1 c#5 e5:2, | d5:3 c5:1 | a4:3 r:1 |
           d5:2 c5:1 bb4 | c5:3 r:1 | c5:2 d5:1 f5 | d5:3 r:1 | e5:2 d5:1 bb4 | c#5:2 e5, | d5:2 f5 | d5:2 c#5'''
    n = s.mel('fl', b.at, B, 78, ends=b.end); s.arp('hp', b, '0 2 3 4 5 4 3 2', .5, 'd3', 'd5', 50); s.bass('db', b, 'R:3 5:1', 64); s.pad(['vc', 'va', 'v2', 'v1'], b, 'd3', 'd5', 44); s.tenor('bn', b.sub(8, 16), 'd3', 'd4', 60); s.drum(('kit2', 'shake_d'), b, 'x.o.x.o.', 44); s.drum(('kit', 'log_l'), b.sub(8, 16), 'x.....x.', 48); s.answer('gl', n, 'd5', 'f6', 'u u', rate=1, vel=42, every=2)
    # ---- between: bells that don't keep to the bar
    q = s.part('Dm | Bb | Gm | A7 | Dm | Bb | Em7b5 | A7', 'between'); s.arp('bal', q, '0 2 . 1 3 . 2 .', .5, 'd4', 'd5', 56, bass=False); s.bass('db', q, 'R:1.5 R:2.5', 62); s.mel('gl', q.at, 'r:1 a5:1 f5:2 | r:2 d6:2 | r:1 g5:1 d6:2 | r:2 e6:2 | r:1 f6:1 d6:2 | r:2 bb5:2 | r:1 e6:1 bb5:2 | r:2 c#6:2', 44, lead=False); s.drum(('kit', 'log_l'), q, 'x.....x. | x..x....', 48); s.drum(('kit2', 'shake_d'), q, '..x...x.', 44); s.mel('cel', q.at, 'd3:4 | d3:2 f3:2, | g3:3 bb3:1 | a3:4, | f3:3 a3:1 | bb3:2 f3:2, | g3:2 bb3:2 | a3:2 c#4:2', 60, lead=False)
    # ---- C: solid ground, in F
    s.key('F', 'major'); k = s.part('F | C/E | Dm | Am | Bb | F/A | Gm7 | C7 | F | C/E | Dm | Bb | Gm7 | Bbm6 | F/C | A7', 'C')
    C = '''a4:2 g4:1 f4 | g4:3 r:1 | f4:2 g4:1 a4 | e4:3 r:1 | d4:2 e4:1 f4 | a4:2 f4, | g4:2 f4:1 d4 | e4:3 r:1 |
           a4:2 g4:1 f4 | g4:3 r:1 | f4:2 g4:1 a4 | bb4:3 r:1 | bb4:2 a4:1 g4 | g4:2 f4, | a4:2 g4:1 f4 | e4:3 r:1'''
    n = s.mel('hn', k.at, C, 82, ends=k.end); s.mel('cel', k.at, C, 66, ends=k.end, lead=False); s.pad(['vc', 'va', 'v2', 'v1'], k, 'c3', 'f5', 50); s.arp('hp', k, '0 2 4 5 6 5 4 2', .5, 'c3', 'f5', 52); s.bass('cb', k, 'R:4', 60); s.answer('fl', n, 'c5', 'a5', 'u u', rate=1, vel=54); s.drum(('kit', 'frame_low'), k, 'x.....x.', 48)
    s.key('D', 'minor'); a3 = s.part(ca, 'A3'); n = s.mel('bn', a3.at, A, 88, ends=a3.end); s.mel('clar', a3.at, A, 70, up=12, lead=False); s.answer('fl', n, 'a5', 'f6', 'd d', rate=.5, vel=52, least=2.9); bog(a3, 4, True); s.pad(['vc', 'va', 'v2', 'v1'], a3, 'd3', 'd5', 48)
    o = s.part('Gm | Dm/F | Em7b5 | A7 | Dm | Dm', 'out'); bog(o.sub(0, 4), -6); s.mel('bn', o.at, 'g3:2 a3:1 bb3 | a3:2 f3, | g3:2 f3:1 e3 | e3:3 r:1 | d3:4 | r:4', 72, lead=False); s.mel('gl', o.bar(4), 'r:1 a5:1 d6:2 | f6:4', 44, lead=False); s.pad(['vc', 'va', 'v2'], o.sub(0, 5), 'd3', 'a4', 42); s.slow(o.bar(3), o.bar(5), .86); s.tempo(o.bar(5), 78)
    for p, db in ((i, -2), (a, -.5), (a2, .7), (b, -.3), (q, -2), (k, .3), (a3, 1.3), (o, -1.2)): s.level(p.at, db); s.level(p.end - .5, db)
    return s

def glowcap():
    """The Glowcap Deep: mushrooms as tall as houses, and each one hums. Thumb pianos, vibraphone and plucked strings, in F with a raised fourth."""
    s = Song('glowcap', 96, 4, 'F', 'lydian', seed=43, T=2.4, dark=1.0, wet=1.05, swing=.04)
    s.band('kal kalo vib mar clar fl ob z1 z2 z3 db vc va v2 v1 gl ch kit kit2 cel vbw hp', kal=-2.5, vib=-6.5, clar=-.5)
    ca = 'F | G/F | Em7 | Am7 | F | G/F | C/E | Dm7 G | F | G/F | Em7 | Am7 | Dm7 | G7sus4 | C | C'
    A = '''c5:.5 d5 e5:1 c5 a4 | b4:.5 c5 d5:1 b4 g4, | g4:.5 a4 b4:1 d5 b4 | c5:2 r:2 | c5:.5 d5 e5:1 c5 a4 | b4:.5 c5 d5:1 g5 d5, | e5:1 d5:.5 c5 g4:1 c5 | d5:2 r:2 |
           c5:.5 d5 e5:1 c5 a4 | b4:.5 c5 d5:1 b4 g4, | g4:.5 a4 b4:1 d5 b4 | c5:2 r:2 | f5:.5 e5 d5:1 c5 a4 | d5:.5 e5 f5:1 d5 c5, | c5:3 r:1 | r:4'''
    def spores(p, v=0, full=False):
        s.chop(['z3', 'z2', 'z1'], p, 'x..x..x.', vel=56 + v, lo='c3', hi='c5'); s.bass('db', p, 'R:1.5 R:1.5 5:1', 68 + v); s.drum(('kit2', 'shake_d'), p, 'xoxoxoxo', 46 + v); s.drum(('kit', 'wood'), p, '..x..x.. | ..x..x.x', 36 + v)
        if full: s.drum(('kit', 'conga_h'), p, 'x..x..xo', 48 + v); s.drum(('kit', 'conga_l'), p, '....x...', 50 + v)
    i = s.part('F | G/F | F | G/F', 'intro'); s.arp('kalo', i, '0 2 1 3 2 4 3 1', .5, 'c4', 'c6', 56, bass=False); s.mel('ch', i.at, 'a5:4 | b5:4 | a5:4 | g5:4', 46, lead=False); s.bass('db', i.sub(2, 4), 'R:1.5 R:2.5', 58)
    a = s.part(ca, 'A'); n = s.mel('kal', a.at, A, 82, ends=a.end); spores(a); s.answer('vib', n, 'a4', 'g5', 'u u u', vel=54)
    a2 = s.part(ca, 'A2'); n = s.mel('clar', a2.at, A, 80, ends=a2.end); s.mel('kal', a2.at, A, 62, lead=False); spores(a2, 2, True); s.pad(['vc', 'va', 'v2'], a2, 'c3', 'c5', 42); s.answer('vib', n, 'a4', 'g5', 'u u u', vel=54)
    # ---- B: in among the stems, in A minor
    s.key('A', 'minor'); b = s.part('Am9 | Em7 | Fmaj7 | C/E | Dm7 | Am/C | Bm7b5 | E7 | Am9 | Em7 | F | C/E | Dm7 | Fm6 | C/G | G7', 'B')
    B = '''e5:3 d5:1 | b4:3 r:1 | c5:3 b4:1 | g4:3 r:1 | a4:2 b4:1 c5 | e5:2 c5, | d5:2 c5:1 b4 | b4:3 r:1 |
           e5:3 d5:1 | b4:3 r:1 | c5:3 d5:1 | e5:3 r:1 | f5:2 e5:1 d5 | d5:2 c5, | e5:2 d5:1 c5 | d5:3 r:1'''
    n = s.mel('fl', b.at, B, 76, ends=b.end); s.arp('vib', b, '0 2 1 3 2 4 3 1', .5, 'f3', 'e5', 52, ring=2.4, bass=False); s.bass('db', b, 'R:3 5:1', 62); s.pad(['vc', 'va', 'v2', 'v1'], b, 'c3', 'c5', 42); s.tenor('cel', b.sub(8, 16), 'f3', 'd4', 58); s.drum(('kit2', 'shake_d'), b.sub(8, 16), 'x.o.x.o.', 42); s.answer('gl', n, 'g5', 'g6', 'u u', rate=1, vel=42, every=2, skip=1)
    # ---- between: only the glow
    s.key('F', 'lydian'); q = s.part('F | G/F | F | G/F | Ab | Bb/Ab | Ab | G7sus4', 'between'); s.arp('kalo', q, '0 2 1 3 2 4 3 1', .5, 'c4', 'c6', 56, bass=False); s.arp('kal', q, '4 . 3 . 5 . 2 .', .5, 'c4', 'g5', 46, bass=False); s.mel('ch', q.at, 'a5:4 | b5:4 | a5:4 | g5:4 | c6:4 | bb5:4 | c6:4 | c6:4', 48, lead=False); s.bass('db', q, 'R:1.5 R:2.5', 56)
    # ---- C: the largest of them, in C; the Theme
    s.key('C', 'major'); k = s.part('C | Am7 | F | G | C/E | Am7 | F G | C | F | C/E | Dm7 | G | Am7 | F | Dm7 G7 | C', 'C')
    C = s.steps(THEME + ' | ' + REPLY, 'c4')
    n = s.mel('clar', k.at, C, 80, ends=k.end); s.mel('fl', k.at, C, 64, up=12, lead=False); s.tenor('cel', k, 'e3', 'd4', 62); s.arp('kalo', k, '0 2 1 3 2 4 3 1', .5, 'c4', 'c6', 52, bass=False); s.arp('hp', k, '0 2 4 5 6 5 4 2', .5, 'c3', 'c5', 48); s.bass('db', k, 'R:2 5:2', 64); s.pad(['va', 'v2', 'v1'], k, 'g3', 'c5', 46); s.drum(('kit2', 'shake_d'), k, 'x.o.x.o.', 44); s.answer('gl', n, 'e6', 'g7', 'u u u', vel=44)
    s.key('F', 'lydian'); a3 = s.part(ca, 'A3'); n = s.mel('clar', a3.at, A, 88, ends=a3.end); s.mel('kal', a3.at, A, 74, lead=False); s.mel('fl', a3.at, A, 62, lead=False); s.under('ob', n, vel=56); spores(a3, 4, True); s.pad(['vc', 'va', 'v2', 'v1'], a3, 'c3', 'c5', 46); s.answer('vib', n, 'a4', 'g5', 'u u u', vel=54)
    o = s.part('F | G/F | F | G/F | F | F', 'out'); s.arp('kalo', o.sub(0, 5), '0 2 1 3 2 4 3 1', .5, 'c4', 'c6', 52, bass=False); s.mel('kal', o.at, 'c5:.5 d5 e5:1 c5 a4 | b4:.5 c5 d5:1 b4 g4, | c5:.5 d5 e5:1 c5 a4 | b4:3 r:1 | a4:4 | r:4', 62, lead=False); s.bass('db', o.sub(0, 5), 'R:1.5 R:2.5', 54); s.mel('ch', o.bar(3), 'd6:4 | c6:4 | r:4', 44, lead=False); s.slow(o.bar(3), o.bar(5), .88); s.tempo(o.bar(5), 96)
    for p, db in ((i, -2), (a, -.5), (a2, .5), (b, -.5), (q, -2.3), (k, .5), (a3, 1.3), (o, -1.5)): s.level(p.at, db); s.level(p.end - .5, db)
    return s

SONGS = ['shore', 'fen', 'glowcap']
