"""The third region: the Broken Steppe, the Buried City and the Bone Fields."""
from score import Song, THEME, REPLY

def steppe():
    """The Broken Steppe: open fifths and a horse's gait, for zither, horn and frame drum; and then the cracks."""
    s = Song('steppe', 100, 4, 'D', 'dorian', seed=47, T=2.2, dark=1.05)
    s.band('tra fl hn cel db z2 z3 s3 vc va v2 v1 kit kit2 kit3 stk clar tune cb rec', tra=0, hn=0, stk=-8, tune=dict(vol=-1.5, far=.5))
    ca = 'Dm | F | G | C | Dm | Dm/F | C | Dm | Gm7 | Dm/F | Em7 | Am | F | Bb | C | Dm'      # the Theme at a horse's gait
    A1 = '3:1.5 5:.5 8:2 | 7:1.5 5:.5 3:2, | 4:1.5 6:.5 8:1 9 | 9:3 r:1 | 10:1.5 9:.5 8:2 | 5:1.5 8:.5 10:2, | 11:1.5 10:.5 9:1 7 | 8:3 r:1'
    A2 = '11:2.5 10:.5 8:1 | 10:2.5 8:.5 5:1, | 9:1.5 8:.5 6:1 4 | 5:3 r:1 | 10:1.5 11:.5 12:2 | 11:1.5 10:.5 8:2, | 9:1.5 11:.5 10:1 9 | 8:3 r:1'; A = s.steps(A1 + ' | ' + A2, 'd4')
    def ride(p, v=0, full=False):
        s.drum(('kit', 'frame_low'), p, 'x..xx..xx..xx.x.', 54 + v, fill='x..xx..xx.xxx.xx'); s.drum(('kit2', 'seeds_d'), p, 'x.oxx.oxx.oxx.ox', 44 + v); s.chop(['z3', 'z2'], p, 'x..xx.xx', vel=54 + v, lo='d3', hi='a4', length=.5); s.bass('db', p, 'R:2 5:1.5 5:.5', 70 + v)
        if full: s.drum(('kit3', 'tamb'), p, '....x.......x...', 46 + v); s.drum(('kit', 'frame_high'), p, '......x.......xo', 48 + v)
    i = s.part('D5 | D5 | C5 | D5', 'intro'); s.drum(('kit', 'frame_low'), i, 'x..xx..xx..xx.x.', 50); s.mel('tra', i.at, 'r:2 d4:.5 a4:.5 d5:1 | r:4 | r:2 c4:.5 g4:.5 c5:1 | a4:1 g4:1 d4:2', 62, lead=False); s.pad(['vc', 'va'], i, 'd3', 'a4', 42)
    a = s.part(ca, 'A'); n = s.mel('tra', a.at, A, 82, ends=a.end); ride(a); s.pad(['vc', 'va'], a.sub(8, 16), 'd3', 'a4', 42)
    a2 = s.part(ca, 'A2'); n = s.mel('fl', a2.at, A, 80, up=12, ends=a2.end); s.mel('tra', a2.at, A, 68, lead=False); ride(a2, 2, True); s.pad(['vc', 'va', 'v2'], a2, 'd3', 'd5', 44); s.tenor('cel', a2, 'd3', 'c4', 58)
    # ---- B: the wide ground
    b = s.part('F | C/E | Dm | Am | Bb | F/A | Gm7 | A7sus4 | F | C/E | Dm | G/B | Bb | C | Dm | A7sus4', 'B')
    B1 = 'f4:2 g4:1 a4 | g4:3 r:1 | d4:2 e4:1 f4 | e4:3 r:1 | d4:2 f4:1 bb4 | a4:3 r:1 | g4:2 f4:1 d4 | e4:3 r:1'; B2 = 'f4:2 g4:1 a4 | g4:3 r:1 | a4:2 g4:1 f4 | g4:3 r:1 | bb4:2 a4:1 f4 | g4:2 e4, | '; B = B1 + ' | ' + B2 + 'f4:2 e4 | d4:2 e4'
    n = s.mel('hn', b.at, B, 82, ends=b.end); s.mel('tune', b.bar(8), B2 + 'f4:2 e4 | d4:2 e4', 78, up=12, lead=False); s.pad(['vc', 'va', 'v2', 'v1'], b, 'c3', 'e5', 50); s.strum('stk', b, 'D . D u D . D u', vel=54, lo='g3', hi='e5', n=3); s.bass('db', b, 'R:2 5:1.5 a:.5', 68); s.drum(('kit', 'frame_low'), b, 'x..xx..xx..xx.x.', 50); s.drum(('kit2', 'seeds_d'), b, 'x.oxx.oxx.oxx.ox', 42); s.answer('fl', n, 'a5', 'f6', 'u u', rate=1, vel=52, every=2)
    q = s.part('D5 | D5 | C5 | C5 | D5 | F | C | D5', 'between'); s.mel('tra', q.at, 'd4:1 a4:.5 g4 a4:2 | r:4 | c4:1 g4:.5 f4 g4:2 | r:4 | d4:1 a4:.5 g4 a4:2 | r:4 | c4:1 g4:.5 f4 g4:2 | a4:3 r:1', 66, lead=False); s.mel('rec', q.bar(1), 'r:2 d5:1 a4 | r:4 | r:2 c5:1 g4 | r:4 | r:2 c5:1 a4', 56, lead=False); s.pad(['vc', 'va'], q, 'c3', 'a4', 40); s.drum(('kit2', 'seeds_d'), q, 'x.oxx.oxx.oxx.ox', 40)
    # ---- C: the cracks
    s.key('A', 'phryg'); k = s.part('Am | Bb | Am | Gm | Am | Bb | C | A | Dm | Eb | Dm | Cm | Bb | Gm | A7sus4 | A7', 'C')
    C = '''a3:1.5 bb3:.5 c4:2 | bb3:3 r:1 | a3:1.5 bb3:.5 c4:2 | d4:3 r:1 | e4:1.5 d4:.5 c4:2 | d4:1.5 c4:.5 bb3:2, | c4:1.5 bb3:.5 g3:2 | a3:3 r:1 |
           d4:1.5 e4:.5 f4:2 | eb4:3 r:1 | d4:1.5 e4:.5 f4:2 | g4:3 r:1 | f4:1.5 eb4:.5 d4:2 | d4:1.5 c4:.5 bb3:2, | d4:2 e4 | c#4:3 r:1'''
    s.mel('cel', k.at, C, 86, ends=k.end); s.arp('s3', k, '0 0 1 0 2 0 1 0', .5, 'a2', 'a3', 52, ring=.5); s.bass('cb', k, 'R:4', 60); s.drum(('kit', 'tom_l'), k, 'x.....x...x.....', 48); s.drum(('kit', 'frame_low'), k, 'x..xx..xx..xx.x.', 52); s.drum(('kit3', 'shake_s'), k, '....x.......x...', 44); s.pad(['va', 'v2'], k, 'e4', 'e5', 44)
    s.key('D', 'dorian'); a3 = s.part(ca, 'A3'); s.mel('tra', a3.at, A, 86, ends=a3.end); s.mel('rec', a3.at, s.steps(A1, 'd4'), 74, lead=False); s.mel('clar', a3.bar(8), s.steps(A2, 'd4'), 72, lead=False); s.mel('fl', a3.at, A, 64, up=12, lead=False); ride(a3, 4, True); s.pad(['vc', 'va', 'v2', 'v1'], a3, 'd3', 'd5', 50); s.tenor('hn', a3, 'a3', 'a4', 60)
    b2 = s.part('F | C/E | Dm | G/B | Bb | C | Dm | Dm', 'B2'); s.mel('tune', b2.at, B2 + 'f4:2 e4 | d4:3 r:1', 84, up=12, ends=b2.end); s.mel('hn', b2.at, B2 + 'f4:2 e4 | d4:3 r:1', 76, lead=False); s.pad(['vc', 'va', 'v2', 'v1'], b2, 'c3', 'e5', 52); s.strum('stk', b2, 'D . D u D . D u', vel=56, lo='g3', hi='e5', n=3); s.bass('db', b2, 'R:2 5:1.5 a:.5', 70); s.drum(('kit', 'frame_low'), b2, 'x..xx..xx..xx.x.', 54); s.drum(('kit2', 'seeds_d'), b2, 'x.oxx.oxx.oxx.ox', 44)
    o = s.part('Bb | C | D5 | D5 | D5', 'out'); s.mel('tra', o.at, 'f4:1.5 a4:.5 bb4:2 | g4:1.5 e4:.5 c4:2, | d4:1 a4:.5 g4 a4:2 | d4:4 | r:4', 66, lead=False); s.pad(['vc', 'va'], o.sub(0, 4), 'c3', 'a4', 42); s.drum(('kit', 'frame_low'), o.sub(0, 3), 'x..xx..xx..xx.x.', 46); s.slow(o.bar(2), o.bar(4), .88); s.tempo(o.bar(4), 100)
    for p, db in ((i, -2), (a, -.6), (a2, .5), (b, .3), (q, -2.3), (k, 0), (a3, 1.4), (b2, 1.2), (o, -1.5)): s.level(p.at, db); s.level(p.end - .5, db)
    return s

def city():
    """The Buried City: streets under the sand. Flute over hand drums, a procession in the halls, and a market that has been closed for a thousand years."""
    s = Song('city', 88, 4, 'D', 'hijaz', seed=53, T=2.5, dark=1.05)
    s.band('fl clar psp cel hp db z2 z3 vc va v2 v1 kit kit2 kit3 hn tune cb ob vib', psp=-4, hn=-3, tune=dict(vol=-1.5, far=.5), hp=-7)
    ca = 'D | Cm | D | Eb | Gm | Cm | Eb | D | D | Cm | Gm | Eb | Cm | Eb | D | D'
    A = '''a5:2 bb5:.5 a5 g5:1 | g5:3 r:1 | f#5:2 g5:.5 f#5 eb5:1 | eb5:3 r:1 | g5:2 a5:1 bb5 | c6:2 g5, | g5:1 f#5 eb5:2 | d5:3 r:1 |
           a5:2 bb5:.5 a5 g5:1 | g5:3 r:1 | bb5:2 a5:.5 g5 d5:1 | eb5:3 r:1 | c5:1 eb5 g5:2 | g5:1 f#5 eb5:2, | f#5:1 eb5 d5:2~ | d5:3 r:1'''
    def drums(p, v=0, full=False):
        s.drum(('kit', 'dum'), p, 'x.....x.x....... | x.....x.x.....x.', 62 + v); s.drum(('kit', 'tek'), p, '...x..........x. | ...x....x...x.oo'.replace('x....x', '.....x'), 50 + v); s.drum(('kit2', 'seeds_d'), p, 'x.o.x.o.', 42 + v); s.bass('db', p, 'R:1.5 R:.5 5:2', 68 + v)
        if full: s.drum(('kit', 'ka'), p, '.x...x.x..x..x.x', 38 + v); s.drum(('kit3', 'tamb'), p, '....x.......x...', 46 + v)
    i = s.part('D5 | D5 | D | D | Cm/D | D', 'intro'); s.drum(('kit', 'dum'), i, 'x.....x.x.......', 56); s.drum(('kit', 'tek'), i.sub(2, 6), '...x........x...', 44); s.mel('clar', i.bar(2), 'a4:2 bb4:.5 a4 g4:1 | f#4:3 r:1 | g4:1 f#4 eb4:2 | d4:4', 64, lead=False); s.pad(['vc', 'va'], i, 'd3', 'a4', 42); s.bass('db', i.sub(2, 6), 'R:4', 58)
    a = s.part(ca, 'A'); n = s.mel('fl', a.at, A, 80, ends=a.end); drums(a); s.answer('psp', n, 'a4', 'g5', 'u u', rate=.5, vel=52, least=2.9); s.arp('hp', a, '0 2 3 . 4 3 . 2', .5, 'd3', 'd5', 50); s.pad(['vc', 'va'], a.sub(8, 16), 'd3', 'a4', 42)
    a2 = s.part(ca, 'A2'); n = s.mel('clar', a2.at, A, 82, ends=a2.end); s.mel('psp', a2.at, A, 62, lead=False); drums(a2, 2, True); s.arp('hp', a2, '0 2 3 . 4 3 . 2', .5, 'd3', 'd5', 50); s.pad(['vc', 'va', 'v2'], a2, 'd3', 'd5', 46); s.answer('ob', n, 'bb4', 'a5', 'u u', rate=.5, vel=52, least=2.9)
    # ---- B: the halls
    s.key('G', 'harm'); b = s.part('Gm | D7/F# | Eb | Bb/D | Cm | Gm/Bb | Am7b5 | D7 | Gm | D7/F# | Eb | Bb/D | Cm | Eb | D7sus4 | D7', 'B')
    B1 = 'd4:2 c4:1 bb3 | a3:3 r:1 | bb3:2 a3:1 g3 | f3:3 r:1 | eb4:2 d4:1 c4 | bb3:2 g3, | c4:2 bb3:1 a3 | f#3:3 r:1'; B2 = 'd4:2 c4:1 bb3 | a3:3 r:1 | g4:2 f4:1 eb4 | d4:3 r:1 | eb4:2 d4:1 c4 | bb3:2 g3, | g3:2 a3 | a3:2 f#3'
    n = s.mel('cel', b.at, B1 + ' | ' + B2, 84, ends=b.end); s.mel('hn', b.bar(8), B2, 64, lead=False); s.arp('hp', b, '0 2 4 5 6 5 4 2', .5, 'd3', 'd5', 50); s.bass('cb', b, 'R:4', 60); s.pad(['va', 'v2', 'v1'], b, 'd4', 'g5', 46); s.drum(('kit', 'dum'), b, 'x.......x.......', 52); s.answer('fl', n, 'a5', 'd6', 'u u', rate=1, vel=52, every=2, skip=1)
    s.key('D', 'hijaz'); q = s.part('D5 | D5 | Cm/D | D | D5 | D5 | Eb/D | D', 'between'); s.drum(('kit', 'dum'), q, 'x.....x.x.......', 54); s.drum(('kit', 'tek'), q, '...x........x... | ...x......x.x.x.', 44); s.mel('psp', q.at, 'a5:.5 bb5 a5:3 | r:4 | g5:.5 a5 g5:3 | f#5:3 r:1 | a5:.5 bb5 a5:3 | r:4 | g5:.5 f#5 eb5:3 | d5:3 r:1', 62, lead=False); s.pad(['vc', 'va'], q, 'd3', 'a4', 40); s.bass('db', q, 'R:4', 56)
    # ---- C: the market
    k = s.part('D | D | Cm | D | Eb | D | Cm | D | Gm | Gm | Cm | Cm | Eb | Cm | D | D', 'C')
    C = '''d5:.5 eb5 f#5:1 f#5:.5 g5 a5:1 | a5:.5 g5 f#5:1 f#5:2, | c5:.5 d5 eb5:1 eb5:.5 f#5 g5:1 | g5:.5 f#5 eb5:1 d5:2, | g5:.5 a5 bb5:1 bb5:.5 a5 g5:1 | a5:.5 g5 f#5:1 f#5:2, | g5:.5 f#5 eb5:1 eb5:.5 d5 c5:1 | d5:3 r:1 |
           d5:1 g5 bb5:2 | bb5:.5 a5 g5:1 g5:2, | c5:1 eb5 g5:2 | g5:.5 f#5 eb5:1 eb5:2, | g5:.5 a5 bb5:1 bb5:.5 a5 g5:1 | g5:.5 f#5 eb5:1 eb5:.5 d5 c5:1, | d5:.5 eb5 f#5:1 f#5:.5 eb5 d5:1 | d5:2 r:2'''
    s.mel('psp', k.at, C, 80, ends=k.end); s.mel('clar', k.at, C, 74, lead=False); drums(k, 4, True); s.drum(('kit3', 'clap'), k.sub(8, 16), '....x.......x.x.', 40); s.chop(['z3', 'z2'], k, 'x..x..x.', vel=56, lo='d3', hi='a4', length=.5); s.pad(['vc', 'va', 'v2'], k.sub(8, 16), 'd3', 'd5', 44)
    a3 = s.part(ca, 'A3'); s.mel('fl', a3.at, A, 86, ends=a3.end); s.mel('tune', a3.at, A, 72, lead=False); s.tenor('cel', a3, 'd3', 'd4', 62); drums(a3, 4, True); s.arp('hp', a3, '0 2 3 . 4 3 . 2', .5, 'd3', 'd5', 52); s.pad(['vc', 'va', 'v2', 'v1'], a3, 'd3', 'd5', 50)
    o = s.part('Gm | Cm | Eb | D | D5 | D5', 'out'); s.mel('clar', o.at, 'bb4:2 a4:1 g4 | g4:2 eb4, | g4:1 f#4 eb4:2 | d4:4~ | d4:3 r:1 | r:4', 66, lead=False); s.pad(['vc', 'va', 'v2'], o.sub(0, 5), 'd3', 'bb4', 44); s.drum(('kit', 'dum'), o.sub(0, 4), 'x.....x.x.......', 50); s.bass('db', o.sub(0, 5), 'R:4', 56); s.arp('hp', o.sub(0, 4), '0 2 3 . 4 3 . 2', .5, 'd3', 'd5', 44); s.slow(o.bar(3), o.bar(5), .87); s.tempo(o.bar(5), 88)
    for p, db in ((i, -2), (a, -.6), (a2, .5), (b, 0), (q, -2.2), (k, .8), (a3, 1.4), (o, -1.5)): s.level(p.at, db); s.level(p.end - .5, db)
    return s

def bones():
    """The Bone Fields: a long way across, and not much to say. Oboe over low strings; and once, in the middle, somebody has left flowers."""
    s = Song('bones', 66, 4, 'E', 'minor', seed=59, T=2.9, dark=1.15, wet=1.1)
    s.band('ob cel clar fl kal hp vc va v2 v1 cb kit kit2 vat hn tune tim vib', kal=-2, hp=-7.5, hn=-4, tune=dict(vol=-2, far=.55), tim=-12)
    ca = 'Em | C | Am | Bm | Em | C | Am Bm | Em | Am | Em/G | F#m7b5 | Bm | C | Am7 | Bm7 | Em'      # the Theme, by somebody who has walked a long way
    slow = '3:1 5 8:2 | 7:1 6 3 r | 4:1 6 8 9 | 9:2 7:1 r | 10:1.5 9:.5 8:2 | 6:1 8 10 r | 11:1 10 9 7 | 8:3 r:1'; A = s.steps(slow + ' | ' + REPLY, 'e4')
    i = s.part('E5 | E5 | C | B7sus4 B7', 'intro'); s.pad(['vc', 'va'], i, 'e3', 'b4', 46); s.bass('cb', i, 'R:4', 56); s.drum(('kit', 'log_l'), i, 'x.....x. | ........', 42); s.mel('clar', i.bar(1), 'r:2 b3:1 e4 | g4:3 r:1 | f#4:2 d#4', 58, lead=False)
    a = s.part(ca, 'A'); n = s.mel('ob', a.at, A, 78, ends=a.end); s.pad(['vc', 'va', 'v2'], a, 'e3', 'g4', 46); s.bass('cb', a, 'R:4', 58); s.drum(('kit', 'log_l'), a, 'x.....x. | ......xo', 40); s.arp('hp', a.sub(8, 16), '0 2 3 4 3 2 . .', .5, 'e3', 'b4', 46)
    # ---- B: the low strings
    s.key('A', 'minor'); b = s.part('Am | Em/G | F | C/E | Dm | Am/C | B7sus4 | B7 | Am | Em/G | F | C | Dm | F | B7sus4 | B7', 'B')
    B1 = 'a3:2 b3:1 c4 | b3:3 r:1 | a3:2 g3:1 f3 | g3:3 r:1 | f3:2 a3 | c4:2 a3, | b3:2 e4 | d#4:3 r:1'; B2 = 'c4:2 d4:1 e4 | b3:3 r:1 | c4:2 b3:1 a3 | g3:3 r:1 | a3:2 d4 | c4:2 a3, | e4:2 f#4 | d#4:3 r:1'
    n = s.mel('cel', b.at, B1 + ' | ' + B2, 84, ends=b.end); s.mel('tune', b.bar(8), B2, 72, up=12, lead=False); s.pad(['vc', 'va', 'v2'], b.sub(0, 8), 'c3', 'c5', 44); s.pad(['vc', 'va', 'v2'], b.sub(8, 16), 'c3', 'c5', 50); s.bass('cb', b, 'R:4', 60); s.arp('hp', b, '0 2 3 4 5 4 3 2', .5, 'c3', 'c5', 46); s.mel('tim', b.bar(8), 'a2:4 | r:4 | r:4 | r:4 | d3:4 | r:4 | b2:4 | b2:2 b2:2', 52, lead=False); s.answer('fl', n, 'g5', 'd6', 'u u', rate=1, vel=50, every=2, skip=1)
    # ---- C: flowers. The Theme in E major, on the thumb piano
    s.key('E', 'major'); k = s.part('E | C#m7 | A | B | E/G# | C#m7 | F#m7 B7 | E', 'C'); s.mel('kal', k.at, s.steps(THEME, 'e4'), 70, ends=k.end); s.arp('hp', k, '0 2 4 5 6 5 4 2', .5, 'e3', 'e5', 48); s.pad(['va', 'v2', 'v1'], k, 'b3', 'g#5', 42); s.bass('cb', k, 'R:4', 54); s.tenor('clar', k, 'b3', 'b4', 54)
    s.key('E', 'minor'); q = s.part('Em | C | Am6 | B7', 'between'); s.pad(['vc', 'va', 'v2'], q, 'c3', 'g4', 44); s.bass('cb', q, 'R:4', 54); s.drum(('kit', 'log_l'), q, 'x.....x. | ......xo', 40); s.mel('vib', q.at, 'r:1 b4:1 g4:2 | r:1 g4:1 e4:2 | r:1 a4:1 e4:2 | f#4:3 r:1', 50, lead=False)
    a2 = s.part(ca, 'A2'); n = s.mel('ob', a2.at, A, 84, ends=a2.end); s.mel('fl', a2.at, A, 64, lead=False); s.tenor('cel', a2, 'e3', 'd4', 66); s.pad(['vc', 'va', 'v2', 'v1'], a2, 'e3', 'g4', 50); s.bass('cb', a2, 'R:4', 62); s.drum(('kit', 'log_l'), a2, 'x.....x. | x.....xo', 44); s.drum(('kit2', 'shake_s'), a2, '....x...', 40); s.arp('hp', a2, '0 2 3 4 5 4 3 2', .5, 'e3', 'b4', 48); s.tenor('hn', a2.sub(8, 16), 'g3', 'g4', 54, rate=4)
    o = s.part('C | Am6 | E5 | E5 | E5', 'out'); s.mel('clar', o.at, 'g4:2 e4 | f#4:2 e4, | b3:4~ | b3:3 r:1 | r:4', 58, lead=False); s.pad(['vc', 'va'], o.sub(0, 4), 'e3', 'b4', 44); s.bass('cb', o.sub(0, 4), 'R:4', 54); s.drum(('kit', 'log_l'), o.sub(0, 4), 'x.....x. | ........', 38); s.slow(o.bar(2), o.bar(4), .87); s.tempo(o.bar(4), 66)
    for p, db in ((i, -2), (a, -.5), (b, 0), (b.sub(8, 16), 1), (k, -1), (q, -2), (a2, 1.3), (o, -1.5)): s.level(p.at, db); s.level(p.end - .5, db)
    return s

SONGS = ['steppe', 'city', 'bones']
