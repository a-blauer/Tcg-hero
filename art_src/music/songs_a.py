"""The first region under the shop: the Topsoil, the Rootwood and the Amber Barrows."""
from score import Song, THEME, REPLY, WALTZ, WALTZ2

def topsoil():
    """Under the floorboards: a lantern, a shovel, and no hurry. Guitar and clarinet with the Theme, then the cellos, and a darker corner before the way home."""
    s = Song('topsoil', 84, 4, 'F', 'major', seed=11, T=2.1, dark=1.15, wet=1.0)
    s.add('gtr', 'guitar', -5.5, -.28, .22); s.add('clar', 'clarinet', 0, .12, .30); s.add('fl', 'flute', 0, .22, .34); s.add('kal', 'kalimba', -8, .46, .36); s.add('vib', 'vibes', -9, -.46, .42)
    s.add('vc', 'cellos', -13, .30, .40); s.add('va', 'violas', -14, .12, .44); s.add('v2', 'violins', -15, -.16, .46); s.add('v1', 'violins', -15, -.30, .46); s.add('cb', 'bass_pizz', -8, .05, .18); s.add('gl', 'glock', -13, -.35, .5); s.add('hp', 'harp', -7, -.5, .4)
    s.add('kit', 'kit', -12, 0, .26); s.add('kit2', 'kit', -17, .3, .22); s.add('cel', 'cellos', 0, .24, .32)
    i = s.part('F | Dm | Bb | C7sus4 C7', 'intro'); s.pick('gtr', i, 'B 2 3 1 b 3 2 3', vel=58); s.mel('kal', i.bar(2), 'r:2 d5:1 f5:1 | g5:2 e5:2', 58, lead=False)
    # ---- A: the Theme, all sixteen bars of it
    ca = 'F | Dm | Bb | C | F/A | Dm | Bb C7 | F | Bb | F/A | Gm7 | C | Dm7 | Bb | Gm7 C7 | F'; A = s.steps(THEME + ' | ' + REPLY, 'f4')
    a = s.part(ca, 'A'); n = s.mel('clar', a.at, A, 82, ends=a.end); s.pick('gtr', a, 'B 2 3 1 b 3 2 4', vel=60); s.bass('cb', a, 'R:2 5:1.5 a:.5', 70); s.answer('kal', n, 'f4', 'f5', 'u u u', vel=54)
    s.drum(('kit', 'frame_low'), a.sub(8, 16), 'x.....o. | x...o...', 58); s.drum(('kit2', 'seeds_d'), a.sub(8, 16), 'x.o.x.o.', 54); s.pad(['vc', 'va', 'v2'], a.sub(8, 16), 'c3', 'c5', 46)
    # ---- A again, the flute above and the clarinet under it
    a2 = s.part(ca, "A'"); n = s.mel('fl', a2.at, A, 80, ends=a2.end); s.under('clar', n, vel=64); s.pick('gtr', a2, 'B 2 3 4 b 3 2 3', vel=60); s.bass('cb', a2, 'R:1.5 R:.5 5:1 a:1', 72); s.pad(['vc', 'va', 'v2'], a2, 'c3', 'c5', 48)
    s.drum(('kit', 'frame_low'), a2, 'x..o..x. | x..o..xo', 60, fill='x..o.xxo'); s.drum(('kit2', 'seeds_d'), a2, 'xoxoxoxo', 52); s.drum(('kit', 'rim'), a2, '..x...x.', 40); s.answer('gl', n, 'f5', 'f6', 'u u u', vel=48)
    # ---- B: the cellos, in the minor: three steps down, and again from lower
    b = s.part('Dm | Am/C | Bb | F/A | Gm | Dm/F | Eb | C7sus4 C7 | Dm | Am/C | Bb | F/A | Gm | A7 | Dm | C7sus4 C7', 'B')
    B = '''f4:2 e4:1 d4 | e4:2 c4, | d4:2 c4:1 bb3 | c4:3 r:1 | bb3:2 c4:1 d4 | f4:2 d4, | g4:2 f4:1 eb4 | f4:2 e4, |
           f4:2 e4:1 d4 | e4:2 c4, | d4:2 c4:1 bb3 | c4:3 r:1 | bb3:1 c4 d4 g4 | e4:2 c#4, | d4:3 r:1 | c4:2 bb3'''
    n = s.mel('cel', b.at, B, 84, ends=b.end); s.arp('hp', b, '0 2 4 5 6 5 4 2', .5, 'a2', 'c6', 54); s.bass('cb', b, 'R:3 5:1', 68); s.pad(['va', 'v2', 'v1'], b, 'a3', 'f5', 42); s.drum(('kit', 'frame_low'), b.sub(8, 16), 'x.....x.', 54); s.drum(('kit2', 'shake_d'), b.sub(8, 16), '.x.x.x.x', 46); s.answer('fl', n, 'f5', 'c6', 'u u', rate=1, vel=56)
    # ---- between: thumb piano and harp, and room to dig
    c = s.part('F | Dm7 | Bb | C7sus4 | F | Dm7 | Gm7 | C7sus4 C7', 'between'); s.arp('kal', c, '0 2 1 3 2 4 3 1', .5, 'a3', 'c6', 58, bass=False); s.pick('gtr', c, 'B . 3 . b . 2 .', vel=52); s.bass('cb', c, 'R:4', 60); s.mel('vib', c.at, 'a4:3 r:1 | f5:3 r:1 | d5:3 r:1 | c5:3 r:1 | a4:3 r:1 | f5:3 r:1 | d5:3 r:1 | c5:2 bb4', 58, lead=False); s.drum(('kit2', 'seeds_d'), c, 'x.o.x.o.', 46)
    # ---- C: the darker corner: long notes, and one thought that comes back
    k = s.part('Am | Fmaj7 | Am | Fmaj7 | Dm7 | G | Cmaj7 | E7 | Am | Fmaj7 | Dm7 | G | Em7 | Am7 | Bb | C7sus4 C7', 'C')
    C = '''e5:3 d5:1 | c5:3 r:1 | e5:3 g5:1 | a5:3 r:1 | f5:2 e5:1 d5 | d5:2 b4, | e5:2 d5:1 c5 | b4:3 r:1 |
           e5:3 d5:1 | c5:3 r:1 | d5:2 e5:1 f5 | g5:3 r:1 | e5:2 d5:1 b4 | c5:3 r:1 | d5:2 c5:1 bb4 | c5:3 r:1'''
    n = s.mel('fl', k.at, C, 74, ends=k.end); s.arp('vib', k, '0 2 3 4 3 2', 1, 'a3', 'e5', 56, ring=2.5, bass=False); s.pad(['vc', 'va', 'v2', 'v1'], k, 'a2', 'e5', 48); s.bass('cb', k, 'R:4', 62); s.arp('hp', k.sub(8, 16), '0 1 2 3 4 3 2 1', .5, 'e3', 'e5', 46, bass=False); s.drum(('kit', 'frame_hand'), k, 'x...|....', 50); s.drum(('kit', 'frame_low'), k.sub(8, 16), 'x.....x.', 50)
    s.answer('clar', n, 'e4', 'c5', 'd d', rate=1, vel=56); s.run('hp', k.end, 1.5, 'c4', 'c6', 'C7', 50)
    # ---- the Theme for the last time, everybody
    a3 = s.part(ca, "A''"); n = s.mel('clar', a3.at, A, 88, ends=a3.end); s.mel('fl', a3.at, A, 68, lead=False); s.pick('gtr', a3, 'B 2 3 4 b 3 2 4', vel=62); s.bass('cb', a3, 'R:1.5 R:.5 5:1 a:1', 74); s.pad(['vc', 'va', 'v2'], a3, 'c3', 'c5', 52); s.tenor('cel', a3, 'f3', 'f4', 66)
    s.drum(('kit', 'frame_low'), a3, 'x..o..x. | x..o.xxo', 64, fill='x..oxoxx'); s.drum(('kit2', 'seeds_d'), a3, 'xoxoxoxo', 56); s.drum(('kit', 'rim'), a3, '..x...x.', 44); s.drum(('kit2', 'tamb'), a3.sub(8, 16), '..o...x.', 46); s.answer('gl', n, 'f5', 'f6', 'u u u', vel=50)
    o = s.part('F | Dm | Bb | C7sus4 C7 | F | F', 'out'); s.pick('gtr', o.sub(0, 5), 'B 2 3 1 b 3 2 3', vel=54); s.mel('clar', o.at, 'a4:1 c5 f5:2 | e5:1 d5 a4:2, | bb4:2 a4:1 g4 | g4:2 e4, | f4:4 | r:4', 66); s.pad(['vc', 'va', 'v2'], o.sub(0, 5), 'c3', 'c5', 42); s.bass('cb', o.sub(0, 5), 'R:4', 58); s.mel('kal', o.bar(4), 'r:1 a4:.5 c5 f5:1 a5 | f5:2 r:2', 54, lead=False)
    s.slow(o.bar(3), o.bar(5), .86); s.tempo(o.bar(5), 84); s.level(0, -1); s.swell(a.at, a2.at, -1, 0); s.level(c.at, 0); s.level(c.bar(1), -1.5); s.level(k.at, -2); s.level(k.bar(8), -.5); s.level(a3.at, 1.2); s.level(o.at, 0); s.level(o.end, -3); return s

def rootwood():
    """The Rootwood: the Theme as an old waltz, heard among the roots. Clarinet, harp and plucked strings; it strays into a clearing in C, and into a country dance."""
    s = Song('rootwood', 116, 3, 'A', 'dorian', seed=31, T=2.2, dark=1.15)
    s.band('clar fl rec ob cel hp z1 z2 z3 db vc va v2 v1 tune kit kit2 kit3 stk gl vib', hp=-7, tune=dict(vol=-1.5, far=.5), stk=-3)
    ca = 'Am | Em/G | D7/F# | D | Em7 | Am | Em | Am | D7/F# | Am/E | G | Em | Am | Bm7 | D7 | Am'
    A = s.steps(WALTZ + ' | ' + WALTZ2, 'a4')
    def waltz(p, v=0, hi='e5'):
        s.chop(['z2', 'z1'], p, '.xo', rate=1, vel=58 + v, lo='e4', hi=hi, length=.4); s.bass('db', p, 'R:3', 72 + v)
    i = s.part('Am | Em/G | D7/F# | D | Am | Em/G | E7sus4 | E7', 'intro'); s.arp('hp', i, '0 2 3 4 3 2', .5, 'a2', 'c5', 58); s.bass('db', i.sub(4, 8), 'R:3', 62); s.chop(['z2', 'z1'], i.sub(4, 8), '.xo', rate=1, vel=54, lo='e4', hi='e5', length=.4)
    a = s.part(ca, 'A'); n = s.mel('clar', a.at, A, 80, ends=a.end); waltz(a); s.arp('hp', a, '0 2 3 4 3 2', .5, 'a2', 'c5', 50); s.drum(('kit2', 'seeds_d'), a.sub(8, 16), 'x.o.o.', 46)
    a2 = s.part(ca, 'A2'); n = s.mel('fl', a2.at, A, 78, ends=a2.end); s.under('clar', n, vel=64); waltz(a2, 2); s.arp('hp', a2, '0 2 3 4 3 2', .5, 'a2', 'c5', 50); s.pad(['vc', 'va', 'v2'], a2, 'c3', 'a4', 44); s.drum(('kit2', 'seeds_d'), a2, 'x.o.o.', 48); s.drum(('kit', 'frame_low'), a2, 'x..... | x...o.', 50); s.answer('gl', n, 'a5', 'a6', 'u u', rate=.5, vel=46, least=2.9)
    # ---- B: the cellos lead: one step up and a walk down, from three places
    b = s.part('Fmaj7 | Am/E | G | G/B | Am | G/B | D7 | Am | Fmaj7 | Am/E | G | G/B | C | Dm7 | E7 | Am', 'B')
    B = '''c4:2 d4:1 | c4:2 a3:1, | b3:2 c4:1 | b3:2 g3:1, | a3:2 b3:1 | d4:2 b3:1, | c4:1 b3 a3 | a3:2 r:1 |
           c4:2 d4:1 | c4:2 a3:1, | b3:2 c4:1 | d4:2 b3:1, | e4:2 d4:1 | f4:2 d4:1, | e4:1 d4 b3 | a3:2 r:1'''
    n = s.mel('cel', b.at, B, 84, ends=b.end); s.arp('hp', b, '0 2 4 5 4 2', .5, 'a2', 'e5', 56); s.bass('db', b, 'R:3', 66); s.pad(['va', 'v2', 'v1'], b, 'e4', 'e5', 44); s.drum(('kit', 'frame_low'), b.sub(8, 16), 'x.....', 48); s.drum(('kit2', 'seeds_d'), b.sub(8, 16), 'x.o.o.', 44); s.answer('fl', n, 'a5', 'e6', 'u u', rate=1, vel=54)
    q = s.part('Am | D/A | Am | D/A | C | G/B | Am | G', 'between'); s.arp('vib', q, '0 2 1 3 2 1', .5, 'a3', 'e5', 54, ring=2.2, bass=False); s.bass('db', q, 'R:3', 58); s.mel('ob', q.at, 'r:3 | r:3 | r:3 | r:3 | e5:2 d5:1 | d5:2 b4:1, | c5:2 a4:1 | b4:3', 62, lead=False)
    # ---- C: a clearing
    s.key('C', 'major'); k = s.part('C | G/B | Am | Em | F | C/E | Dm7 | G | C | G/B | Am | Em | F | G | C | C | Ab | Eb/G | Fm | C/E | Ab | Bb | E7sus4 | E7', 'C')
    C = '''e5:2 f5:1 | g5:2 d5:1, | e5:2 d5:1 | b4:3, | a4:2 b4:1 | c5:2 e5:1, | d5:2 c5:1 | d5:3, |
           e5:2 f5:1 | g5:2 d5:1, | e5:2 d5:1 | b4:3, | a4:2 c5:1 | b4:2 d5:1 | c5:3~ | c5:2 r:1 |
           c5:2 eb5:1 | bb4:3, | ab4:2 c5:1 | g4:3, | ab4:2 c5:1 | d5:2 f5:1, | e5:2 d5:1 | b4:2 r:1'''
    n = s.mel('fl', k.at, C, 78, ends=k.end, up=0); s.arp('hp', k, '0 2 4 5 4 2', .5, 'c3', 'e5', 56); s.pad(['vc', 'va', 'v2'], k, 'c3', 'g4', 48); s.bass('db', k, 'R:3', 62); s.answer('ob', n, 'g4', 'g5', 'u u', rate=1, vel=52, least=2.9, every=2)
    # ---- a country dance, in D minor
    s.key('D', 'minor'); d = s.part('Dm | C | Dm | Am | Bb | F | Gm7 | A7 | Dm | C | Bb | F | Gm | A7 | Dm | E7', 'D')
    D = '''d5:.5 e5 f5:1 a5 | g5:.5 f5 e5:1 c5, | d5:.5 e5 f5:1 d5 | e5:2 r:1 | d5:.5 e5 f5:1 bb5 | a5:.5 g5 f5:1 c5, | d5:.5 e5 f5:1 g5 | e5:2 r:1 |
           d5:.5 e5 f5:1 a5 | g5:.5 f5 e5:1 c5, | d5:.5 e5 f5:1 d5 | c5:2 r:1 | bb4:.5 c5 d5:1 g5 | e5:.5 d5 c#5:1 a4, | d5:2 f5:1 | e5:2 r:1'''
    n = s.mel('stk', d.at, D, 82, ends=d.end); s.mel('fl', d.at, D, 66, lead=False); s.chop(['z3', 'z2', 'z1'], d, 'x.o', rate=1, vel=58, lo='d3', hi='d5', length=.4); s.bass('db', d, 'R:2 5:1', 74); s.drum(('kit', 'frame_low'), d, 'x..x.. | x..xx.', 58); s.drum(('kit3', 'tamb'), d, '..x.x.', 48); s.drum(('kit2', 'seeds_d'), d, 'xoxoxo', 50); s.tenor('clar', d.sub(8, 16), 'a3', 'c5', 58, rate=3)
    # ---- the tune of the cellos once more, on violins, then the waltz with everybody
    s.key('A', 'dorian'); b2 = s.part('Fmaj7 | Am/E | G | G/B | Am | G/B | D7 | Am | Fmaj7 | Am/E | G | G/B | C | Dm7 | E7 | Am', 'B2'); n = s.mel('tune', b2.at, B, 82, up=12, ends=b2.end); s.tenor('cel', b2, 'e3', 'e4', 62, rate=3); waltz(b2, 0, 'd5'); s.arp('hp', b2, '0 2 4 5 4 2', .5, 'a2', 'e5', 54); s.pad(['vc', 'va'], b2, 'c3', 'e4', 42); s.drum(('kit2', 'seeds_d'), b2, 'x.o.o.', 46)
    a3 = s.part(ca, 'A3'); n = s.mel('clar', a3.at, A, 88, ends=a3.end); s.mel('fl', a3.at, A, 68, lead=False); s.tenor('cel', a3, 'e3', 'e4', 64, rate=3); waltz(a3, 4); s.arp('hp', a3, '0 2 3 4 3 2', .5, 'a2', 'c5', 54); s.pad(['va', 'v2', 'v1'], a3, 'c4', 'd5', 46); s.drum(('kit2', 'seeds_d'), a3, 'x.o.o.', 50); s.drum(('kit', 'frame_low'), a3, 'x..... | x...o.', 54); s.drum(('kit3', 'tamb'), a3.sub(8, 16), '....o.', 46)
    o = s.part('Fmaj7 | Am/E | Dm7 | E7 | Fmaj7 | Am/E | Bm7b5 | E7 | Am | Am | Am | Am', 'out'); s.arp('hp', o.sub(0, 10), '0 2 3 4 3 2', .5, 'a2', 'c5', 52); s.mel('clar', o.at, 'c5:2 d5:1 | c5:2 a4:1, | a4:2 f4:1 | g#4:3, | c5:2 d5:1 | c5:2 a4:1, | b4:2 a4:1 | g#4:2 b4:1 | a4:3~ | a4:3 | r:3 | r:3', 66, lead=False); s.bass('db', o.sub(0, 10), 'R:3', 58); s.pad(['vc', 'va', 'v2'], o.sub(4, 11), 'c3', 'a4', 42); s.mel('vib', o.bar(9), 'r:1 a4 c5 | e5:3 | r:3', 52, lead=False); s.slow(o.bar(6), o.bar(9), .84); s.tempo(o.bar(9), 116)
    for p, db in ((i, -2), (a, -.7), (a2, .3), (b, -.3), (q, -2.5), (k, -.5), (d, .5), (b2, .5), (a3, 1.5), (o, -1.5)): s.level(p.at, db); s.level(p.end - .5, db)
    return s

def amber():
    """The Amber Barrows: late light, straw and leaves. A tune that comes down the stairs one step at a time, a cello that remembers the Theme, and horns for the last of the sun."""
    s = Song('amber', 76, 4, 'D', 'major', seed=33, T=2.4, dark=1.1)
    s.band('ob clar cel hn hp gtr vib fl vc va v2 v1 cb db tune kit kit2 gl', hp=-7, gtr=-7.5, hn=-.5, tune=dict(vol=-1.5, far=.5), vib=-8)
    ca = 'D | A/C# | Bm7 | F#m | G | D/F# | Em7 | A7sus4 A7 | D | A/C# | Bm7 | F#m | G | Gm6 | D/A A7 | D'
    A = '''f#5:2 g5:1 a5 | e5:3 r:1 | d5:2 e5:1 f#5 | c#5:3 r:1 | b4:2 c#5:1 d5 | f#5:2 d5, | e5:2 f#5:1 g5 | e5:3 r:1 |
           f#5:2 g5:1 a5 | e5:3 r:1 | d5:2 e5:1 f#5 | c#5:3 r:1 | b4:1 d5 g5:2 | g5:1 f#5 e5:2, | f#5:1 d5 e5:1.5 d5:.5 | d5:3 r:1'''
    i = s.part('Gmaj7 | D/F# | Em7 | A7sus4 A7', 'intro'); s.arp('hp', i, '0 2 3 4 5 4 3 2', .5, 'd3', 'f#5', 56); s.mel('hn', i.at, 'r:4 | r:2 a3:1 d4 | g4:3 f#4:1 | e4:4', 60, lead=False); s.pad(['vc', 'va'], i, 'd3', 'd4', 40)
    a = s.part(ca, 'A'); n = s.mel('ob', a.at, A, 78, ends=a.end); s.pick('gtr', a, 'B 2 3 4 b 4 3 2', vel=54); s.bass('db', a, 'R:4', 62); s.pad(['vc', 'va', 'v2'], a.sub(8, 16), 'd3', 'd5', 44); s.answer('vib', n, 'a4', 'a5', 'u u u', vel=50)
    a2 = s.part('D | A/C# | Bm7 | F#m | G | Gm6 | D/A A7 | D', 'A2'); n = s.mel('clar', a2.at, 'f#5:2 g5:1 a5 | e5:3 r:1 | d5:2 e5:1 f#5 | c#5:3 r:1 | b4:1 d5 g5:2 | g5:1 f#5 e5:2, | f#5:1 d5 e5:1.5 d5:.5 | d5:3 r:1', 80, ends=a2.end); s.under('ob', n, vel=62, gap=(3, 9)); s.pick('gtr', a2, 'B 2 3 4 b 4 3 2', vel=54); s.bass('db', a2, 'R:2 5:1.5 a:.5', 66); s.pad(['vc', 'va', 'v2'], a2, 'd3', 'd5', 48); s.drum(('kit2', 'seeds_d'), a2, 'x.o.x.o.', 44); s.drum(('kit', 'frame_low'), a2, 'x.......', 46)
    # ---- B: the cello remembers the Theme, in the minor
    s.key('B', 'minor'); b = s.part('Bm | G | Em | F#7sus4 F#7 | Bm | G | Em F#7 | Bm | Em | Bm/D | C#m7b5 | F#7sus4 F#7 | G | Em7 | C#m7b5 F#7 | Bm', 'B')
    B = '''d4:1 f#4 b4:2 | a4:1 g4 d4:2, | e4:1 g4 b4 a4 | b4:2 a#4, | d5:1.5 c#5:.5 b4:2 | g4:1 b4 d5:2, | e5:1 d5 c#5 a#4 | b4:3 r:1 |
           e5:2 d5:1 b4 | d5:2 b4:1 f#4, | c#5:1 b4 g4 e4 | f#4:3 r:1 | d5:1 d5:.5 e5 f#5:2 | e5:1 d5 b4:2, | c#5:1 e5 d5 c#5 | b4:3 r:1'''
    n = s.mel('cel', b.at, B, 84, ends=b.end, up=-12); s.arp('hp', b, '0 2 4 5 6 5 4 2', .5, 'b2', 'f#5', 52); s.bass('cb', b, 'R:4', 58); s.pad(['va', 'v2', 'v1'], b, 'f#4', 'f#5', 42); s.drum(('kit', 'frame_low'), b.sub(8, 16), 'x.....o.', 46); s.answer('fl', n, 'f#5', 'd6', 'u u', rate=1, vel=52)
    s.key('D', 'major'); q = s.part('Bm7 | Em7 | A | D | Bm7 | Em7 | G | A7', 'between'); s.arp('hp', q, '0 3 4 5 6 5 4 3', .5, 'b2', 'a5', 52); s.mel('vib', q.at, 'f#5:3 r:1 | g5:3 r:1 | e5:3 r:1 | f#5:3 r:1 | d5:3 r:1 | e5:3 r:1 | d5:3 r:1 | c#5:3 r:1', 54, lead=False); s.bass('db', q, 'R:4', 54); s.drum(('kit2', 'seeds_d'), q, 'x.o.x.o.', 42)
    # ---- C: horns, and light between the trees
    s.key('G', 'major'); k = s.part('G | D/F# | Em | Bm7 | C | G/B | Am7 | D7 | G | D/F# | Em | Bm7 | C | G/B | Em7 | A7sus4 A7', 'C')
    C1 = 'd4:2 g4 | f#4:1 e4 d4:2, | g4:2 b4 | a4:1 f#4 d4:2, | e4:2 g4 | d4:3 r:1 | c4:1 d4 e4 g4 | f#4:3 r:1'
    C2 = 'd5:2 g5 | f#5:1 e5 d5:2, | g5:2 b5 | a5:1 f#5 d5:2, | e5:2 g5 | d5:3 r:1 | e5:1 f#5 g5 b5 | a5:3 r:1'
    s.mel('hn', k.at, C1, 80, ends=k.bar(8)); n = s.mel('tune', k.bar(8), C2, 82, ends=k.end); s.tenor('hn', k.sub(8, 16), 'a3', 'b4', 62); s.arp('hp', k, '0 2 4 5 6 5 4 2', .5, 'd3', 'g5', 54); s.pad(['vc', 'va', 'v2', 'v1'], k.sub(0, 8), 'd3', 'd5', 46); s.pad(['vc', 'va', 'v2'], k.sub(8, 16), 'd3', 'd5', 52); s.bass('cb', k, 'R:4', 62); s.drum(('kit', 'frame_low'), k.sub(8, 16), 'x.....x.', 50)
    s.key('D', 'major'); a3 = s.part(ca, 'A3'); n = s.mel('ob', a3.at, A, 84, ends=a3.end); s.mel('fl', a3.at, A, 66, lead=False); s.tenor('cel', a3, 'f#3', 'e4', 66); s.pick('gtr', a3, 'B 2 3 4 b 4 3 2', vel=56); s.bass('db', a3, 'R:2 5:1.5 a:.5', 68); s.pad(['va', 'v2', 'v1'], a3, 'a3', 'd5', 48); s.drum(('kit2', 'seeds_d'), a3, 'x.o.x.o.', 46); s.drum(('kit', 'frame_low'), a3, 'x.....x.', 50); s.answer('gl', n, 'a5', 'a6', 'u u u', vel=44, every=2, skip=1)
    o = s.part('Gmaj7 | Gm6 | D/F# | Em7 A7 | D | D', 'out'); s.arp('hp', o.sub(0, 5), '0 2 3 4 5 4 3 2', .5, 'd3', 'f#5', 52); s.mel('clar', o.at, 'b4:1 d5 f#5:2 | e5:2 d5, | a4:3 r:1 | g4:2 e4, | f#4:4 | r:4', 64, lead=False); s.pad(['vc', 'va', 'v2'], o.sub(0, 5), 'd3', 'd5', 42); s.bass('db', o.sub(0, 5), 'R:4', 54); s.mel('vib', o.bar(4), 'r:1 a4 d5 f#5 | a5:4', 50, lead=False); s.slow(o.bar(3), o.bar(5), .84); s.tempo(o.bar(5), 76)
    for p, db in ((i, -2), (a, -.7), (a2, .5), (b, -.2), (q, -2.3), (k, 0), (k.sub(8, 16), 1), (a3, 1.3), (o, -1.5)): s.level(p.at, db); s.level(p.end - .5, db)
    return s

SONGS = ['topsoil', 'rootwood', 'amber']
