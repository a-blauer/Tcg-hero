"""The fourth region and what lies under it: the Fire Below, the Crystal Halls, the Frozen Deep and the Bottom."""
from score import Song, THEME, REPLY

def fire():
    """The Fire Below: hammers somewhere, and a glow on the ceiling. Low brass and drums, a hymn in E flat for whoever works here, and lava going by."""
    s = Song('fire', 104, 4, 'C', 'minor', seed=61, T=2.2, dark=1.1)
    s.band('tbn hn bn clar cel s3 s2 db cb vc va v2 v1 kit kit2 kit3 tune tim ob hp t3 t2', tbn=-.5, hn=-.5, bn=-2, tune=dict(vol=-1.5, far=.5), tim=-10, hp=-8)
    ca = 'Cm | Cm | Ab | G | Cm | Fm | Db | G7 | Cm | Eb | Ab | Fm | Db | G7 | Cm | Cm'
    A = '''c3:1.5 d3:.5 eb3:2 | g3:1.5 f3:.5 eb3:2, | ab3:1.5 g3:.5 f3:1 eb3 | d3:3 r:1 | c3:1.5 d3:.5 eb3:2 | ab3:1.5 g3:.5 f3:2, | f3:1.5 ab3:.5 db4:1 c4 | b3:3 r:1 |
           c4:1.5 bb3:.5 g3:2 | bb3:1.5 ab3:.5 g3:2, | c4:1.5 bb3:.5 ab3:2 | ab3:1.5 g3:.5 f3:2, | f3:1 ab3 db4:2 | d4:1 b3 g3:2, | c4:4~ | c4:2 r:2'''
    def forge(p, v=0, full=False):
        s.drum(('kit', 'tom_l'), p, 'x.....x.x....... | x.....x.x..x....', 58 + v, fill='x.....x.x..xx.xx'); s.drum(('kit', 'frame_low'), p, '....x.......x...', 54 + v); s.drum(('kit3', 'anvil'), p, '........ | ....x.x.', 34 + v); s.chop(['s3', 's2'], p, 'x.xx.xx.', vel=54 + v, lo='c3', hi='ab4', length=.5); s.bass('db', p, 'R:1.5 R:1.5 R:1', 70 + v)
        if full: s.drum(('kit2', 'shake_s'), p, 'x.o.x.o.', 44 + v); s.drum(('kit', 'tom_h'), p, '..........x...x.', 48 + v)
    i = s.part('Cm | Cm | Ab | G7', 'intro'); forge(i); s.pad(['t3', 't2'], i, 'c3', 'g4', 44); s.mel('hn', i.bar(2), 'c4:2 eb4 | d4:2 b3', 62, lead=False)
    a = s.part(ca, 'A'); n = s.mel('tbn', a.at, A, 80, ends=a.end); s.mel('bn', a.at, A, 66, lead=False); forge(a); s.pad(['va', 'v2'], a.sub(8, 16), 'eb4', 'eb5', 42); s.answer('clar', n, 'd4', 'd5', 'u u', rate=.5, vel=56, least=2.9)
    a2 = s.part(ca, 'A2'); s.mel('clar', a2.at, A, 84, up=12, ends=a2.end); s.mel('ob', a2.at, A, 66, up=12, lead=False); s.tenor('hn', a2, 'g3', 'eb4', 62); forge(a2, 3, True); s.pad(['vc', 'va', 'v2'], a2, 'c3', 'c5', 44)
    # ---- B: the hymn
    s.key('Eb', 'major'); b = s.part('Eb | Bb/D | Cm | Gm | Ab | Eb/G | Fm7 | Bb7 | Eb | Bb/D | Cm | Ab | Fm | Db | G7sus4 | G7', 'B')
    B1 = 'g4:2 f4:1 eb4 | f4:2 d4, | eb4:2 d4:1 c4 | d4:3 r:1 | c4:2 d4:1 eb4 | g4:2 eb4, | f4:2 eb4:1 c4 | d4:3 r:1'
    B2 = 'g5:2 f5:1 eb5 | f5:2 d5, | eb5:2 f5:1 g5 | ab5:3 r:1 | ab5:2 g5:1 f5 | f5:2 db5, | c5:2 d5 | b4:3 r:1'
    s.mel('hn', b.at, B1, 84, ends=b.bar(8)); s.mel('tune', b.bar(8), B2, 84, ends=b.end); s.tenor('hn', b.sub(8, 16), 'g3', 'g4', 64); s.pad(['vc', 'va', 'v2', 'v1'], b.sub(0, 8), 'bb2', 'eb5', 48); s.pad(['vc', 'va', 'v2'], b.sub(8, 16), 'bb2', 'eb5', 52); s.bass('cb', b, 'R:2 5:2', 64); s.arp('hp', b, '0 2 4 5 6 5 4 2', .5, 'bb2', 'eb5', 48); s.drum(('kit', 'frame_low'), b, 'x.....x.', 50); s.drum(('kit3', 'anvil'), b.sub(8, 16), '........ | ....x...', 32); s.mel('tim', b.at, 'eb3:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | bb2:2 bb2:1 bb2:1 | eb3:4 | r:4 | r:4 | r:4 | r:4 | r:4 | g2:4 | g2:1 g2:1 g2:.5 g2:.5 g2:1', 60, lead=False)
    s.key('C', 'minor'); q = s.part('Cm | Cm | Fm/C | Cm | Cm | Ab | Db | G7', 'between'); forge(q, -4); s.mel('bn', q.at, 'c3:.5 r c3 eb3 g3:2 | r:4 | c3:.5 r c3 f3 ab3:2 | r:4 | c3:.5 r c3 eb3 g3:2 | ab3:1 g3 eb3:2 | f3:1 ab3 db4:2 | b3:3 r:1', 66, lead=False); s.mel('clar', q.bar(1), 'r:2 g4:1 c5 | r:4 | r:2 g4:1 c5', 60, lead=False)
    # ---- C: lava going by
    s.key('F', 'minor'); k = s.part('Fm | Db | Bbm7 | C7 | Fm | Db | Gb | C7 | Ab | Eb/G | Fm | Db | Bbm | Db | G7sus4 | G7', 'C')
    C = '''ab4:3 g4:1 | f4:3 r:1 | db5:3 c5:1 | bb4:3 r:1 | ab4:3 g4:1 | f4:3 r:1 | bb4:2 ab4:1 gb4 | g4:3 r:1 | c5:3 bb4:1 | bb4:3 r:1 | ab4:2 bb4:1 c5 | db5:3 r:1 | db5:2 c5:1 bb4 | ab4:2 f4, | g4:2 c5 | b4:3 r:1'''
    s.mel('clar', k.at, C, 80, ends=k.end); s.tenor('cel', k, 'f3', 'eb4', 64); s.pad(['t3', 't2'], k, 'c3', 'g4', 44); s.bass('cb', k, 'R:4', 60); s.drum(('kit', 'tom_l'), k, 'x.......x.......', 48); s.arp('hp', k, '0 2 3 4 5 4 3 2', .5, 'c3', 'eb5', 46)
    s.key('C', 'minor'); a3 = s.part(ca, 'A3'); s.mel('tbn', a3.at, A, 88, ends=a3.end); s.mel('clar', a3.at, A, 76, up=12, lead=False); s.mel('tune', a3.at, A, 62, up=24, lead=False); forge(a3, 4, True); s.pad(['vc', 'va', 'v2', 'v1'], a3, 'c3', 'c5', 50); s.mel('tim', a3.at, 'c3:4 | r:4 | r:4 | g2:2 g2:2 | c3:4 | r:4 | r:4 | g2:1 g2:1 g2:.5 g2:.5 g2:1 | c3:4 | r:4 | r:4 | r:4 | r:4 | g2:2 g2:1 g2:1 | c3:4 | c3:4', 62, lead=False)
    o = s.part('Ab | Fm | Db | G7 | Cm | Cm', 'out'); forge(o.sub(0, 4), -5); s.mel('hn', o.at, 'c4:2 bb3:1 ab3 | ab3:2 f3, | f3:2 ab3 | b3:2 d4, | c4:4 | r:4', 68, lead=False); s.pad(['vc', 'va', 'v2'], o.sub(0, 5), 'c3', 'c5', 42); s.slow(o.bar(3), o.bar(5), .88); s.tempo(o.bar(5), 104)
    for p, db in ((i, -2), (a, -.6), (a2, .5), (b, .3), (q, -2), (k, -.5), (a3, 1.4), (o, -1.5)): s.level(p.at, db); s.level(p.end - .5, db)
    return s

def crystal():
    """The Crystal Halls: every step rings. Hand chimes, vibraphone and harp in D with a raised fourth, and the Theme under a ceiling of stars."""
    s = Song('crystal', 80, 4, 'D', 'lydian', seed=67, T=3.0, dark=.95, wet=1.15)
    s.band('ch vib gl fl hp cel vc va v2 v1 cb db vbw tune ob kit kit2 hn clar psp', ch=-1.5, vib=-7, tune=dict(vol=-1.5, far=.55), hn=-3)
    ca = 'D | Bm7 | E7/G# | A | D | Bm7 | E A | D | E7/G# | D/F# | E7 | A | F#m | E/D | E A | D'      # the Theme with its fourth raised
    A = s.steps(THEME + ' | ' + REPLY, 'd4')
    i = s.part('D | E/D | D | E/D', 'intro'); s.arp('vib', i, '0 2 1 3 2 4 3 1', .5, 'f#3', 'e5', 54, ring=3, bass=False); s.mel('gl', i.at, 'r:2 f#6 | r:2 g#6 | r:2 a6 | r:2 b6', 42, lead=False); s.pad(['vbw'], i, 'a4', 'b5', 42)
    a = s.part(ca, 'A'); n = s.mel('ch', a.at, A, 78, ends=a.end); s.answer('gl', n, 'd6', 'd7', 'u u', vel=42, least=2.9); s.arp('vib', a, '0 2 1 3 2 4 3 1', .5, 'f#3', 'e5', 50, ring=2.6, bass=False); s.bass('db', a, 'R:4', 58); s.pad(['vc', 'va', 'v2'], a.sub(8, 16), 'd3', 'e5', 40)
    a2 = s.part(ca, 'A2'); n = s.mel('fl', a2.at, A, 78, ends=a2.end); s.mel('ch', a2.at, A, 60, lead=False); s.arp('hp', a2, '0 2 4 5 6 5 4 2', .5, 'd3', 'e5', 52); s.bass('db', a2, 'R:3 5:1', 62); s.pad(['vc', 'va', 'v2', 'v1'], a2, 'd3', 'e5', 44); s.drum(('kit2', 'tri'), a2, 'x....... | ........', 34); s.drum(('kit2', 'seeds_d'), a2, 'x.o.x.o.', 38); s.under('clar', n, vel=56, gap=(7, 13), want=-5)
    # ---- B: between two sparks, in B minor
    s.key('B', 'minor'); b = s.part('Bm | Bm/A | G | G | Em7 | Em7 | F#7sus4 | F#7 | Bm | A/C# | D | G | Em7 | C#m7b5 | F#7sus4 | F#7', 'B')
    B = '''f#3:2 b3 | d4:3 r:1 | d4:2 c#4:1 b3 | g3:3 r:1 | g3:2 b3 | e4:3 r:1 | e4:2 c#4:1 b3 | a#3:3 r:1 |
           f#3:2 b3 | c#4:3 r:1 | d4:2 e4:1 f#4 | g4:3 r:1 | g4:2 e4 | e4:2 c#4, | b3:2 c#4 | a#3:3 r:1'''
    n = s.mel('cel', b.at, B, 82, ends=b.end); s.arp('hp', b, '0 2 3 4 5 4 3 2', .5, 'b2', 'd5', 50); s.pad(['va', 'v2', 'v1'], b, 'f#4', 'f#5', 42); s.bass('cb', b, 'R:4', 56); s.answer('gl', n, 'd6', 'b6', 'u u', rate=1, vel=40, every=2); s.answer('fl', n, 'b5', 'd6', 'u u', rate=1, vel=50, every=2, skip=1)
    # ---- C: a hall with no ceiling
    s.key('F', 'major'); k = s.part('F | Dm7 | Bb | C | F/A | Dm7 | Bb C | F | Bbmaj7 | F/A | Gm7 | C | Dm7 | Bb | Em7b5 | A7', 'C')
    C1 = 'a4:2 c5 | f5:3 e5:1 | d5:2 f5 | e5:3 r:1 | c5:2 f5 | a5:3 g5:1 | f5:2 e5 | f5:3 r:1'; C2 = 'd5:2 f5 | c5:3 a4:1 | bb4:2 d5 | c5:3 r:1 | a4:2 d5 | f5:3 d5:1 | e5:2 g5 | e5:2 c#5'
    n = s.mel('tune', k.at, C1 + ' | ' + C2, 84, ends=k.end); s.mel('fl', k.bar(8), C2, 64, lead=False); s.tenor('hn', k, 'a3', 'a4', 60); s.arp('hp', k, '0 2 4 5 6 5 4 2', .5, 'c3', 'f5', 54); s.pad(['vc', 'va', 'v2'], k, 'c3', 'c5', 50); s.bass('cb', k, 'R:2 5:2', 62); s.answer('gl', n, 'e6', 'c7', 'u u u', vel=42)
    s.key('D', 'lydian'); q = s.part('D | E/D | D | E/D', 'between'); s.arp('vib', q, '0 2 1 3 2 4 3 1', .5, 'f#3', 'e5', 52, ring=3, bass=False); s.mel('ch', q.at, 'f#5:4 | g#5:4 | a5:4 | g#5:4', 50, lead=False); s.bass('db', q, 'R:4', 52)
    a3 = s.part(ca, 'A3'); s.mel('ch', a3.at, A, 86, ends=a3.end); s.mel('fl', a3.at, A, 72, lead=False); s.mel('tune', a3.at, A, 58, lead=False); s.tenor('cel', a3, 'd3', 'c#4', 62); s.arp('hp', a3, '0 2 4 5 6 5 4 2', .5, 'd3', 'e5', 54); s.arp('psp', a3.sub(8, 16), '3 . 2 . 1 . 2 .', .5, 'a4', 'a5', 40, bass=False); s.bass('db', a3, 'R:2 5:2', 64); s.pad(['vc', 'va', 'v2', 'v1'], a3, 'd3', 'e5', 48); s.drum(('kit2', 'tri'), a3, 'x....... | ........', 36); s.drum(('kit2', 'seeds_d'), a3, 'x.o.x.o.', 40)
    o = s.part('Bm7 | E/D | D | E/D | D | D', 'out'); s.arp('vib', o.sub(0, 5), '0 2 1 3 2 4 3 1', .5, 'f#3', 'e5', 48, ring=3, bass=False); s.mel('fl', o.at, 'f#5:1 e5 d5:2 | e5:3 r:1 | f#5:4 | r:4 | r:4 | r:4', 58, lead=False); s.mel('ch', o.bar(3), 'b4:1 e5 g#5:2 | f#5:4 | r:4', 48, lead=False); s.bass('db', o.sub(0, 5), 'R:4', 52); s.slow(o.bar(3), o.bar(5), .87); s.tempo(o.bar(5), 80)
    for p, db in ((i, -2), (a, -.6), (a2, .4), (b, -.2), (k, 1), (q, -2.3), (a3, 1.3), (o, -1.6)): s.level(p.at, db); s.level(p.end - .5, db)
    return s

def frozen():
    """The Frozen Deep: a bowed psaltery a long way off, cold strings, and in the middle a fire with somebody sitting at it."""
    s = Song('frozen', 60, 4, 'F#', 'minor', seed=71, T=3.3, dark=1.05, wet=1.2)
    s.band('psal fl cel pno gl ch vc va v2 v1 cb tune clar gtr hp vbw kit vat hn', psal=-1, pno=-7.5, gtr=-5.5, tune=dict(vol=-1, far=.55))
    ca = 'F#m | D | A | E | F#m | D | Bm | C#7sus4 C#7 | F#m | D | A/C# | E | Bm7 | C#7 | F#m | F#m'
    A1 = 'c#5:3 b4:1 | a4:3 r:1 | c#5:3 e5:1 | b4:3 r:1 | c#5:3 b4:1 | a4:2 d5, | d5:2 c#5:1 b4 | c#5:3 r:1'; A2 = 'f#5:3 e5:1 | d5:3 r:1 | e5:3 d5:1 | b4:3 r:1 | d5:2 f#5 | f5:2 c#5, | f#5:4~ | f#5:2 r:2'; A = A1 + ' | ' + A2
    i = s.part('F#m | D | F#m | C#7sus4', 'intro'); s.arp('pno', i, '0 2 3 4 3 2 3 .', .5, 'f#2', 'c#5', 48, ring=3); s.mel('gl', i.at, 'r:2 c#6 | r:4 | r:2 f#6 | r:4', 42, lead=False); s.pad(['vbw'], i, 'c#5', 'b5', 40)
    a = s.part(ca, 'A'); n = s.mel('psal', a.at, A, 74, ends=a.end); s.arp('pno', a, '0 2 3 4 3 2 3 2', .5, 'f#2', 'c#5', 48, ring=3); s.pad(['vc', 'va', 'v2'], a.sub(4, 16), 'f#3', 'a4', 42); s.bass('cb', a.sub(4, 16), 'R:4', 54); s.answer('gl', n, 'e6', 'c#7', 'u u', rate=.5, vel=40, least=2.9, every=2, skip=1)
    # ---- B: the strings come in, out of the cold
    b = s.part('D | A/C# | Bm | F#m/A | G | D/F# | Em7 | C#7 | D | A/C# | Bm | F#m | G | Em7 | C#7sus4 | C#7', 'B')
    B = '''a4:1 d5 f#5:2 | e5:3 r:1 | b4:1 d5 f#5:2 | c#5:3 r:1 | b4:1 d5 g5:2 | f#5:2 d5, | e5:2 d5:1 b4 | c#5:3 r:1 |
           a4:1 d5 f#5:2 | e5:3 r:1 | d5:1 f#5 b5:2 | a5:3 r:1 | b5:2 a5:1 g5 | g5:2 e5, | f#5:2 g#5 | f5:3 r:1'''
    s.mel('tune', b.at, B, 82, ends=b.end); s.tenor('cel', b, 'e3', 'e4', 64); s.arp('hp', b, '0 2 4 5 6 5 4 2', .5, 'c#3', 'e5', 48); s.pad(['vc', 'va', 'v2'], b, 'c#3', 'c#5', 48); s.bass('cb', b, 'R:4', 58)
    # ---- C: a fire. Guitar and clarinet, the Theme in A
    s.key('A', 'major'); k = s.part('A | F#m7 | D | E | A/C# | F#m7 | Bm7 E7 | A', 'C'); s.pick('gtr', k, 'B 2 3 4 b 4 3 2', vel=56); s.mel('clar', k.at, s.steps(THEME, 'a3'), 72, ends=k.end); s.pad(['vc', 'va'], k.sub(4, 8), 'a2', 'e4', 40)
    s.key('F#', 'minor'); a2 = s.part(ca, 'A2'); n2 = s.mel('psal', a2.at, A, 80, ends=a2.end); s.mel('fl', a2.at, A, 68, lead=False); s.mel('tune', a2.bar(8), A2, 62, lead=False); s.tenor('cel', a2, 'e3', 'd4', 62); s.arp('pno', a2, '0 2 3 4 5 4 3 2', .5, 'f#2', 'c#5', 50, ring=3); s.pad(['vc', 'va', 'v2', 'v1'], a2, 'f#3', 'c#5', 48); s.bass('cb', a2, 'R:4', 58); s.answer('gl', n2, 'e6', 'c#7', 'u u', rate=.5, vel=40, least=2.9, every=2, skip=1)
    o = s.part('D | E | F#m | F#m', 'out'); s.arp('pno', o.sub(0, 3), '0 2 3 4 3 2 3 .', .5, 'f#2', 'c#5', 46, ring=3); s.pad(['vc', 'va', 'v2'], o.sub(0, 3), 'f#3', 'a4', 42); s.mel('psal', o.at, 'a4:2 d5 | b4:2 e5, | c#5:4 | r:4', 58, lead=False); s.mel('gl', o.bar(2), 'r:2 c#6:1 f#6:1 | a6:4', 42, lead=False); s.slow(o.bar(1), o.bar(3), .88); s.tempo(o.bar(3), 60); s.breathe(b, k, to=.95)
    for p, db in ((i, -2), (a, -.7), (b, .8), (k, -1.3), (a2, 1.2), (o, -1.6)): s.level(p.at, db); s.level(p.end - .5, db)
    return s

def bottom():
    """The Bottom. There is nothing under this. A hymn of low strings and brass, bells, and the Theme at half its pace, looked at from the other side."""
    s = Song('bottom', 63, 4, 'G', 'minor', seed=73, T=3.6, dark=1.1, wet=1.15)
    s.band('hn cel tub vc va v2 v1 cb tbn tbn2 tba tim hp tune fl clar kit ob bn vat', hn=0, tub=-9, tim=-11, hp=-8, tune=dict(vol=-1, far=.55), tbn=-7, tbn2=-8, tba=-9)
    i = s.part('Gm | Eb/G | Cm/G | D7sus4 D7', 'intro'); s.pad(['cb', 'vc', 'va'], i, 'g1', 'g4', 46); s.mel('tub', i.at, 'g4:4 | r:4 | g4:4 | r:4', 52, up=0, lead=False); s.arp('hp', i, '0 1 2 3 4 3 2 1', .5, 'g2', 'd5', 44)
    a = s.part('Gm | Dm/F | Eb | Bb/D | Cm | Gm/Bb | Am7b5 | D7 | Gm | Dm/F | Eb | Bb/D | Cm | D7 | Gm | Gm', 'A')
    A1 = 'g3:2 a3:1 bb3 | a3:3 r:1 | g3:2 a3:1 bb3 | d4:3 r:1 | eb4:2 d4:1 c4 | d4:2 bb3, | c4:2 bb3:1 a3 | f#3:3 r:1'; last = 'g3:2 a3:1 bb3 | d4:3 r:1 | eb4:2 f4:1 g4 | f4:3 r:1 | eb4:2 d4:1 c4 | d4:2 a3, | bb3:2 a3 | g3:3 r:1'
    n = s.mel('cel', a.at, A1 + ' | ' + last, 82, ends=a.end); s.pad(['vc', 'va', 'v2'], a, 'd3', 'bb4', 46); s.bass('cb', a, 'R:4', 58); s.arp('hp', a, '0 2 3 4 5 4 3 2', .5, 'g2', 'd5', 44); s.answer('clar', n, 'f4', 'd5', 'u u', rate=1, vel=52, every=2, skip=1)
    # ---- B: the Theme, slowly, in the minor
    b = s.part('Gm | Gm/F | Eb | Gm/D | Cm | Eb | D7sus4 | D7 | Gm | Gm/F | Eb | Gm/D | Cm | D7 | Gm | G7', 'B')
    B = 'bb3:2 d4:2 | g4:4, | f4:2 eb4:2 | bb3:4, | c4:2 eb4:2 | g4:2 bb4:2, | a4:4 | f#4:4, | bb4:3 a4:1 | g4:4, | eb4:2 g4:2 | bb4:4, | c5:2 bb4:2 | a4:2 f#4:2, | g4:4 | g4:2 f4:2'
    n = s.mel('hn', b.at, B, 84, ends=b.end); s.pad(['tba', 'tbn2', 'tbn'], b, 'g2', 'd4', 50); s.pad(['vc', 'va', 'v2', 'v1'], b, 'd3', 'g5', 48); s.bass('cb', b, 'R:4', 62); s.arp('hp', b, '0 2 3 4 5 6 5 4', .5, 'g2', 'g5', 46); s.mel('tub', b.at, 'g4:4 | r:4 | r:4 | r:4 | r:4 | r:4 | d5:4 | r:4 | g4:4 | r:4 | r:4 | r:4 | r:4 | r:4 | g4:4 | r:4', 56, lead=False); s.mel('tim', b.at, 'g2:4 | r:4 | r:4 | r:4 | c3:4 | r:4 | d3:4 | d3:2 d3:2 | g2:4 | r:4 | r:4 | r:4 | c3:4 | d3:2 d3:2 | g2:4 | r:4', 56, lead=False); s.answer('fl', n, 'd5', 'bb5', 'u u', rate=1, vel=50, least=3.9, every=2)
    # ---- C: and there is light here after all
    s.key('C', 'minor'); k = s.part('Ab | Eb/G | Fm7 | Cm | Db | Ab/C | Bbm7 | Eb7 | Ab | Eb/G | Fm7 | Cm | Db | Bbm7 | D7sus4 | D7', 'C')
    C = '''c5:2 db5:1 eb5 | bb4:3 r:1 | ab4:2 bb4:1 c5 | g4:3 r:1 | f4:2 ab4 | c5:2 ab4, | db5:2 c5:1 bb4 | bb4:3 r:1 |
           c5:2 db5:1 eb5 | g5:3 r:1 | ab5:2 g5:1 f5 | eb5:3 r:1 | f5:2 eb5:1 db5 | db5:2 bb4, | c5:2 a4 | a4:2 f#4'''
    n = s.mel('tune', k.at, C, 82, ends=k.end); s.tenor('cel', k, 'f3', 'eb4', 64); s.arp('hp', k, '0 2 4 5 6 5 4 2', .5, 'c3', 'f5', 50); s.pad(['vc', 'va', 'v2'], k, 'c3', 'c5', 50); s.bass('cb', k, 'R:4', 62); s.answer('ob', n, 'bb4', 'bb5', 'u u', rate=1, vel=50, every=2)
    s.key('G', 'minor'); a2 = s.part('Gm | Dm/F | Eb | Bb/D | Cm | D7 | Gm | Gm', 'A2'); s.mel('tune', a2.at, last, 88, up=12, ends=a2.end); s.mel('hn', a2.at, last, 82, lead=False); s.mel('cel', a2.at, last, 72, lead=False); s.pad(['tba', 'tbn2', 'tbn'], a2, 'g2', 'd4', 54); s.pad(['vc', 'va', 'v2', 'v1'], a2, 'd3', 'd5', 54); s.bass('cb', a2, 'R:2 5:2', 66); s.arp('hp', a2, '0 2 4 5 6 5 4 2', .5, 'g2', 'g5', 48); s.mel('tub', a2.at, 'g4:4 | r:4 | r:4 | r:4 | r:4 | d5:4 | g4:4 | r:4', 58, lead=False); s.mel('tim', a2.at, 'g2:4 | r:4 | r:4 | r:4 | c3:4 | d3:1 d3:1 d3:2 | g2:4 | g2:4', 62, lead=False)
    o = s.part('Eb | Cm6 | Gm | Gm', 'out'); s.pad(['cb', 'vc', 'va', 'v2'], o.sub(0, 3), 'g1', 'bb4', 46); s.mel('clar', o.at, 'bb3:2 c4:1 d4 | eb4:2 c4, | d4:4 | r:4', 60, lead=False); s.mel('tub', o.bar(2), 'g4:4 | r:4', 50, lead=False); s.arp('hp', o.sub(0, 3), '0 1 2 3 4 3 2 1', .5, 'g2', 'd5', 42); s.slow(o.at, o.bar(3), .87); s.tempo(o.bar(3), 63); s.breathe(a, b, k, to=.95)
    for p, db in ((i, -2), (a, -.7), (b, .6), (k, .5), (a2, 2), (o, -1.5)): s.level(p.at, db); s.level(p.end - .5, db)
    return s

SONGS = ['fire', 'crystal', 'frozen', 'bottom']
