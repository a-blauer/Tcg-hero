"""Far from the lift, and in the halls of whoever lives there: one darker song for every three layers. They are played under fights, so they are quieter, with room in the middle, and no less written out."""
from score import Song

def far1():
    """Lantern low: the Topsoil, the Rootwood and the Amber Barrows past where the light goes. Plucked bass on tiptoe, a clarinet down where it is dark."""
    s = Song('far_1', 84, 4, 'D', 'minor', seed=79, T=2.5, dark=1.2, wet=1.05, swing=.04)
    s.band('clar fl bn mar vib z2 z3 db vc va v2 v1 cel hp kit kit2 kit3 gl t2 cb', mar=-8, kit=-10, t2=-16, bn=-2)
    ca = 'Dm | Dm | Bb | A7 | Dm | Gm | Em7b5 | A7 | Dm | Dm/C | Bb | F/A | Gm | A7 | Dm | Dm'
    A = '''a3:1 d4:.5 e4 f4:2 | f4:.5 e4 d4:1 a3:2, | bb3:1 d4:.5 e4 f4:2 | e4:2 c#4:1 r | a3:1 d4:.5 e4 f4:2 | g4:.5 f4 d4:1 bb3:2, | bb3:1 d4:.5 e4 g4:2 | e4:3 r:1 |
           d4:1 f4:.5 g4 a4:2 | a4:.5 g4 f4:1 d4:2, | d4:1 f4:.5 a4 bb4:2 | a4:2 f4:1 r | g4:1 bb4:.5 a4 g4:2 | e4:1 g4:.5 e4 c#4:2, | d4:3 r:1 | r:4'''
    def tiptoe(p, v=0, full=False):
        s.bass('db', p, 'R:1 .:.5 5:.5 R:1 a:1', 70 + v); s.drum(('kit', 'frame_mute'), p, 'x...x.x. | x..x..xo', 50 + v); s.drum(('kit2', 'wood'), p, '..x....x | ..x..x..', 38 + v)
        if full: s.chop(['z3', 'z2'], p, '...x..x.', vel=54 + v, lo='d3', hi='a4', length=.4); s.drum(('kit2', 'shake_d'), p, 'x.o.x.o.', 42 + v)
    i = s.part('Dm | Dm | Dm | A7', 'intro'); tiptoe(i); s.pad(['t2'], i, 'a3', 'f4', 40); s.mel('mar', i.at, 'r:2 f4:.5 a4 d5:1 | r:4 | r:2 f4:.5 a4 d5:1 | c#5:2 r', 52, lead=False)
    a = s.part(ca, 'A'); n = s.mel('clar', a.at, A, 82, ends=a.end); tiptoe(a); s.pad(['vc', 'va'], a.sub(8, 16), 'd3', 'a4', 40); s.answer('mar', n, 'd4', 'd5', 'u u u', vel=52, least=2.9)
    a2 = s.part(ca, 'A2'); s.mel('bn', a2.at, A, 84, ends=a2.end); s.mel('fl', a2.at, A, 66, up=12, lead=False); tiptoe(a2, 2, True); s.arp('vib', a2, '. 2 . 3 . 4 . 3', .5, 'f3', 'f5', 46, ring=2, bass=False); s.pad(['vc', 'va', 'v2'], a2, 'd3', 'd5', 42)
    # ---- B: something moved
    b = s.part('Gm | Dm/F | Eb | Dm | Gm | Dm/F | Em7b5 | A7 | Bb | F/A | Gm7 | Dm | Eb | C7/E | A7sus4 | A7', 'B')
    B = '''d5:3 c5:1 | a4:3 r:1 | bb4:3 g4:1 | a4:3 r:1 | d5:3 c5:1 | a4:2 d5, | d5:2 bb4 | c#5:3 r:1 |
           f5:3 d5:1 | c5:3 r:1 | d5:3 bb4:1 | a4:3 r:1 | g4:2 bb4 | c5:2 e5, | d5:2 e5 | c#5:3 r:1'''
    s.mel('fl', b.at, B, 76, ends=b.end); s.arp('hp', b, '0 2 3 . 4 3 . 2', .5, 'd3', 'd5', 50); s.bass('db', b, 'R:3 5:1', 64); s.pad(['vc', 'va', 'v2'], b, 'c3', 'c5', 44); s.tenor('cel', b.sub(8, 16), 'd3', 'c4', 60); s.drum(('kit', 'frame_low'), b, 'x.......', 46); s.drum(('kit2', 'shake_d'), b.sub(8, 16), 'x.o.x.o.', 40)
    q = s.part('Dm | Dm | Eb/D | Dm | Dm | Dm | Eb/D | A7', 'between'); tiptoe(q, -2); s.mel('mar', q.at, 'd4:.5 f4 a4:1 g4:.5 f4 d4:1 | r:4 | d4:.5 g4 bb4:1 g4:2 | r:4 | d4:.5 f4 a4:1 g4:.5 f4 d4:1 | r:4 | d4:.5 g4 bb4:1 g4:2 | a4:2 e4', 60, lead=False); s.mel('z3', q.bar(1), 'r:1 a2:.5 d3:.5 r:.5 f3:.5 d3:1 | r:4 | r:1 a2:.5 d3:.5 r:.5 f3:.5 a3:1 | r:4 | r:1 f3:.5 a3:.5 r:.5 d3:.5 a2:1', 64, lead=False)
    # ---- C: an old camp, still warm
    s.key('F', 'major'); k = s.part('F | C/E | Dm7 | Am | Bb | F/A | Gm7 | C7 | F | C/E | Dm7 | Am | Bb | Gm7 | Em7b5 | A7', 'C')
    C = '''c4:1.5 d4:.5 f4:2 | e4:1.5 d4:.5 c4:2, | d4:1.5 e4:.5 f4:2 | e4:3 r:1 | d4:1.5 c4:.5 bb3:2 | c4:1.5 bb3:.5 a3:2, | bb3:1.5 a3:.5 g3:1 bb3 | c4:3 r:1 |
           c4:1.5 d4:.5 f4:2 | g4:1.5 f4:.5 e4:2, | f4:1.5 e4:.5 d4:2 | c4:3 r:1 | d4:1.5 e4:.5 f4:2 | g4:1.5 f4:.5 d4:2, | bb3:2 d4 | c#4:3 r:1'''
    n = s.mel('cel', k.at, C, 82, ends=k.end); s.arp('vib', k, '0 2 1 3 2 4 3 1', .5, 'f3', 'd5', 48, ring=2.2, bass=False); s.bass('db', k, 'R:2 5:2', 62); s.pad(['va', 'v2', 'v1'], k, 'c4', 'd5', 42); s.answer('clar', n, 'f4', 'd5', 'u u', rate=1, vel=52, least=2.9); s.drum(('kit2', 'shake_d'), k, 'x.o.x.o.', 40); s.drum(('kit', 'frame_low'), k, 'x.....x.', 44)
    s.key('D', 'minor'); a3 = s.part(ca, 'A3'); s.mel('clar', a3.at, A, 88, ends=a3.end); s.mel('bn', a3.at, A, 72, lead=False); s.mel('fl', a3.at, A, 64, up=12, lead=False); tiptoe(a3, 4, True); s.pad(['vc', 'va', 'v2', 'v1'], a3, 'd3', 'd5', 46)
    o = s.part('Gm | A7 | Dm | Dm', 'out'); tiptoe(o.sub(0, 3), -5); s.mel('clar', o.at, 'g4:.5 f4 d4:1 bb3:2 | c#4:2 a3, | d4:4 | r:4', 64, lead=False); s.pad(['vc', 'va'], o.sub(0, 3), 'd3', 'a4', 38)
    for p, db in ((i, -1.5), (a, -.4), (a2, .4), (b, 0), (q, -1.5), (k, -.3), (a3, 1), (o, -1)): s.level(p.at, db); s.level(p.end - .5, db)
    return s

def far2():
    """Under dark water: the Drowned Shore, the Black Fen and the Glowcap Deep, far in. Harp in a slow circle, an oboe calling, and something answering."""
    s = Song('far_2', 72, 4, 'C', 'minor', seed=83, T=3.0, dark=1.2, wet=1.2)
    s.band('ob clar fl hp vib vbw cel vc va v2 v1 cb db kit kit2 kit3 mar gl hn bn', hp=-6.5, hn=-3)
    ca = 'Cm | Cm/Bb | Ab | G7 | Cm | Eb/Bb | Am7b5 | Ab G7 | Cm | Cm/Bb | Ab | Eb/G | Fm | G7 | Cm | Cm'
    A1 = 'g4:1 c5 eb5:2 | eb5:1 d5 c5:2, | c5:1 bb4 ab4:2 | g4:3 r:1 | g4:1 c5 eb5:2 | g5:1 f5 eb5:2, | eb5:1 d5 c5:2 | c5:2 b4:1 r'; last = 'g4:1 c5 eb5:2 | g5:1 f5 eb5:2, | c5:1 eb5 ab5:2 | g5:3 r:1 | f5:1 g5 ab5:2 | g5:1 f5 d5:2, | c5:3 r:1 | r:4'; A = A1 + ' | ' + last
    def pool(p, v=0):
        s.arp('hp', p, '0 2 3 4 . 3 4 2', .5, 'g2', 'g4', 52 + v, ring=2.4); s.bass('cb', p, 'R:4', 56 + v)
    i = s.part('Cm | Cm/Bb | Ab | G7sus4 G7', 'intro'); pool(i); s.hit('kit3', 'sea', i.at, 52); s.pad(['vbw'], i, 'g4', 'eb5', 42); s.mel('gl', i.at, 'r:2 g6 | r:4 | r:2 eb6 | r:4', 40, lead=False)
    a = s.part(ca, 'A'); n = s.mel('ob', a.at, A, 76, ends=a.end); pool(a); s.pad(['vc', 'va', 'v2'], a.sub(8, 16), 'c3', 'c5', 42); s.answer('vib', n, 'f4', 'eb5', 'u u', rate=.5, vel=50, least=2.9); s.hit('kit3', 'sea', a.bar(8), 50)
    a2 = s.part('Cm | Cm/Bb | Ab | Eb/G | Fm | G7 | Cm | Cm', 'A2'); n = s.mel('fl', a2.at, last, 80, ends=a2.end); s.under('clar', n, vel=66); pool(a2, 2); s.pad(['vc', 'va', 'v2', 'v1'], a2, 'c3', 'c5', 46); s.drum(('kit', 'frame_hand'), a2, 'x...|....', 44)
    # ---- B: the answer, low down
    s.key('F', 'minor'); b = s.part('Fm | Cm/Eb | Db | Cm | Bbm | Fm/Ab | Gm7b5 | C7 | Fm | Cm/Eb | Db | Ab/C | Bbm | Db | G7sus4 | G7', 'B')
    B = '''f3:2 g3:1 ab3 | g3:3 r:1 | ab3:2 bb3:1 db4 | c4:3 r:1 | db4:2 c4:1 bb3 | c4:2 ab3, | bb3:2 ab3:1 g3 | g3:3 r:1 |
           f3:2 g3:1 ab3 | g3:3 r:1 | db4:2 eb4:1 f4 | eb4:3 r:1 | f4:2 eb4:1 db4 | db4:2 ab3, | c4:2 g3 | b3:3 r:1'''
    n = s.mel('cel', b.at, B, 84, ends=b.end); s.mel('bn', b.at, B, 62, lead=False); s.arp('mar', b, '. 2 . 3 . 1 2 .', .5, 'c4', 'c5', 48, bass=False); s.bass('db', b, 'R:1.5 R:2.5', 62); s.pad(['va', 'v2', 'v1'], b, 'f4', 'f5', 42); s.answer('fl', n, 'g5', 'db6', 'u u', rate=1, vel=50, every=2); s.drum(('kit', 'log_l'), b, 'x.....x. | ......x.', 40)
    q = s.part('Cm | Ab/C | Cm | G7/B', 'between'); pool(q, -2); s.mel('vib', q.at, 'r:1 g4 eb5:2 | r:1 ab4 eb5:2 | r:1 g4 eb5:2 | d5:3 r:1', 50, lead=False); s.hit('kit3', 'sea', q.at, 52)
    # ---- C: light from above, E flat
    s.key('Eb', 'major'); k = s.part('Eb | Gm/D | Cm7 | Bb | Ab | Eb/G | Fm7 | Bb7 | Eb | Gm/D | Cm7 | Abmaj7 | Fm7 | Abm6 | G7sus4 | G7', 'C')
    C1 = 'g4:3 f4:1 | d4:3 r:1 | eb4:3 g4:1 | f4:3 r:1 | c4:2 eb4 | bb4:2 g4, | ab4:2 g4:1 f4 | f4:3 r:1'; C2 = 'g5:3 f5:1 | d5:3 r:1 | eb5:3 g5:1 | g5:3 r:1 | ab5:2 g5:1 f5 | f5:2 eb5, | c5:2 d5 | b4:3 r:1'
    s.mel('hn', k.at, C1, 78, ends=k.bar(8)); s.mel('fl', k.bar(8), C2, 76, ends=k.end); s.arp('hp', k, '0 2 4 5 6 5 4 2', .5, 'bb2', 'eb5', 50); s.pad(['vc', 'va', 'v2', 'v1'], k, 'bb2', 'eb5', 46); s.bass('cb', k, 'R:4', 58); s.tenor('cel', k.sub(8, 16), 'eb3', 'eb4', 58)
    s.key('C', 'minor'); a3 = s.part(ca, 'A3'); n = s.mel('ob', a3.at, A, 82, ends=a3.end); s.mel('fl', a3.at, A, 62, lead=False); s.under('clar', n, vel=60); pool(a3, 3); s.pad(['vc', 'va', 'v2', 'v1'], a3, 'c3', 'c5', 46); s.drum(('kit', 'frame_hand'), a3, 'x...|....', 46); s.answer('gl', n, 'eb6', 'c7', 'u u', vel=40, least=2.9, every=2, skip=1)
    o = s.part('Ab | G7 | Cm | Cm', 'out'); pool(o.sub(0, 3), -3); s.mel('clar', o.at, 'c5:1 bb4 ab4:2 | g4:1 f4 d4:2, | c4:4 | r:4', 60, lead=False); s.pad(['vc', 'va'], o.sub(0, 3), 'c3', 'g4', 40); s.slow(o.bar(1), o.bar(3), .88); s.tempo(o.bar(3), 72)
    for p, db in ((i, -1.5), (a, -.5), (a2, .5), (b, 0), (q, -1.8), (k, .3), (a3, 1), (o, -1.2)): s.level(p.at, db); s.level(p.end - .5, db)
    return s

def far3():
    """What the sand kept: the Broken Steppe, the Buried City and the Bone Fields, far in. Hand drums and a low pulse, a zither that asks and an oboe that doesn't say."""
    s = Song('far_3', 92, 4, 'A', 'phryg', seed=89, T=2.4, dark=1.15)
    s.band('tra ob clar cel s3 z3 db cb vc va v2 v1 kit kit2 kit3 fl psp hn hp', tra=-.5, hn=-3, psp=-7)
    ca = 'Am | Bb | Am | Gm | Am | Bb | Dm | E7 | Am | Bb | C | Gm | F | E7 | Am | Am'
    A = '''a4:.5 bb4 a4:1 e4:2 | f4:.5 g4 f4:1 d4:2, | a4:.5 bb4 c5:1 a4:2 | g4:3 r:1 | a4:.5 bb4 c5:1 e5:2 | f5:.5 e5 d5:1 bb4:2, | f5:.5 e5 d5:1 a4:2 | g#4:3 r:1 |
           a4:.5 bb4 a4:1 e4:2 | f4:.5 g4 f4:1 d4:2, | g4:.5 a4 c5:1 e5:2 | d5:3 r:1 | c5:.5 d5 c5:1 a4:2 | b4:.5 c5 b4:1 g#4:2, | a4:3 r:1 | r:4'''
    def prowl(p, v=0, full=False):
        s.arp('s3', p, '0 . 0 1 0 . 0 2', .5, 'a2', 'a3', 54 + v, ring=.5); s.drum(('kit', 'dum'), p, 'x.....x...x..... | x.....x...x...x.', 58 + v); s.drum(('kit', 'tek'), p, '....x.......x... | ....x.......x.xx', 44 + v); s.drum(('kit2', 'seeds_d'), p, 'x.o.x.o.', 42 + v); s.bass('db', p, 'R:1.5 R:1.5 5:1', 66 + v)
        if full: s.drum(('kit3', 'tamb'), p, '....x.......x...', 42 + v); s.drum(('kit', 'ka'), p, '.x.x...x.x.x...x', 34 + v)
    i = s.part('Am | Am | Bb/A | Am', 'intro'); prowl(i); s.mel('tra', i.at, 'r:4 | a4:.5 bb4 a4:1 e4:2 | r:4 | a4:.5 bb4 a4:1 e4:2', 60, lead=False)
    a = s.part(ca, 'A'); s.mel('tra', a.at, A, 82, ends=a.end); prowl(a); s.pad(['vc', 'va'], a.sub(8, 16), 'd3', 'a4', 40)
    a2 = s.part(ca, 'A2'); n = s.mel('ob', a2.at, A, 80, ends=a2.end); s.mel('tra', a2.at, A, 60, lead=False); prowl(a2, 2, True); s.pad(['vc', 'va', 'v2'], a2, 'd3', 'e5', 44); s.answer('fl', n, 'd5', 'b5', 'u u', rate=.5, vel=52, least=2.9)
    # ---- B: carved over a door
    s.key('D', 'minor'); b = s.part('Dm | Am/C | Bb | F/A | Gm | Dm/F | Em7b5 | A7 | Dm | Am/C | Bb | F/A | Gm | Bb | E7sus4 | E7', 'B')
    B1 = 'd4:2 e4:1 f4 | e4:3 r:1 | d4:2 c4:1 bb3 | a3:3 r:1 | bb3:2 c4:1 d4 | f4:2 d4, | e4:2 d4:1 bb3 | c#4:3 r:1'; B2 = 'd4:2 e4:1 f4 | e4:3 r:1 | f4:2 e4:1 d4 | c4:3 r:1 | bb3:2 d4:1 g4 | f4:2 d4, | e4:2 d4 | b3:3 r:1'
    n = s.mel('cel', b.at, B1 + ' | ' + B2, 84, ends=b.end); s.mel('hn', b.bar(8), B2, 62, lead=False); s.arp('hp', b, '0 2 3 4 5 4 3 2', .5, 'a2', 'd5', 48); s.bass('cb', b, 'R:4', 60); s.pad(['va', 'v2', 'v1'], b, 'd4', 'f5', 44); s.drum(('kit', 'dum'), b, 'x.......x.......', 48); s.drum(('kit2', 'seeds_d'), b.sub(8, 16), 'x.o.x.o.', 40); s.answer('ob', n, 'g4', 'f5', 'u u', rate=1, vel=52, every=2, skip=1)
    s.key('A', 'phryg'); q = s.part('Am | Am | Bb/A | Am | Gm/A | Gm/A | Bb/A | E7', 'between'); prowl(q, -3); s.mel('psp', q.at, 'a5:.5 bb5 a5:1 e5:2 | r:4 | f5:.5 g5 f5:1 d5:2 | r:4 | g5:.5 a5 g5:1 d5:2 | r:4 | f5:.5 g5 f5:1 d5:2 | e5:3 r:1', 58, lead=False); s.mel('clar', q.bar(1), 'r:2 e4:.5 f4 e4:1 | r:4 | r:2 e4:.5 f4 e4:1 | r:4 | r:2 bb3:.5 c4 d4:1', 58, lead=False)
    # ---- C: open sky, a long time ago
    s.key('C', 'major'); k = s.part('C | G/B | Am | Em | F | C/E | Dm7 | G | C | G/B | Am | F | Dm7 | Fm6 | E7sus4 | E7', 'C')
    C = '''e5:1.5 d5:.5 c5:1 e5 | d5:3 r:1 | c5:1.5 b4:.5 a4:1 c5 | b4:3 r:1 | a4:1.5 b4:.5 c5:1 f5 | e5:2 c5, | d5:1.5 c5:.5 a4:1 c5 | b4:3 r:1 |
           e5:1.5 d5:.5 c5:1 e5 | d5:3 r:1 | c5:1.5 d5:.5 e5:1 a5 | a5:3 r:1 | f5:1.5 e5:.5 d5:1 f5 | d5:2 c5, | b4:2 a4 | g#4:3 r:1'''
    s.mel('fl', k.at, C, 76, ends=k.end); s.tenor('cel', k, 'e3', 'e4', 62); s.arp('hp', k, '0 2 4 5 6 5 4 2', .5, 'c3', 'e5', 48); s.pad(['va', 'v2', 'v1'], k, 'g3', 'e5', 46); s.bass('cb', k, 'R:4', 58); s.drum(('kit2', 'seeds_d'), k, 'x.o.x.o.', 38); s.drum(('kit', 'dum'), k, 'x.......x.......', 44)
    s.key('A', 'phryg'); a3 = s.part(ca, 'A3'); s.mel('tra', a3.at, A, 86, ends=a3.end); s.mel('clar', a3.at, A, 76, lead=False); s.mel('ob', a3.at, A, 60, lead=False); prowl(a3, 4, True); s.pad(['vc', 'va', 'v2', 'v1'], a3, 'd3', 'e5', 48)
    o = s.part('F | E7 | Am | Am', 'out'); prowl(o.sub(0, 3), -5); s.mel('clar', o.at, 'c5:.5 d5 c5:1 a4:2 | b4:2 g#4, | a4:4 | r:4', 62, lead=False); s.pad(['vc', 'va'], o.sub(0, 3), 'd3', 'a4', 38)
    for p, db in ((i, -1.5), (a, -.4), (a2, .4), (b, .2), (q, -1.6), (k, 0), (a3, 1), (o, -1.2)): s.level(p.at, db); s.level(p.end - .5, db)
    return s

def far4():
    """Cold iron: the Fire Below, the Crystal Halls and the Frozen Deep, far in. A piano with the lid down, strings that shiver, and a horn that doesn't give up."""
    s = Song('far_4', 76, 4, 'B', 'minor', seed=97, T=3.0, dark=1.15, wet=1.15)
    s.band('pno hn clar fl cel t1 t2 t3 vc va v2 v1 cb db tub kit kit2 kit3 vib gl ob tune tim hp', pno=-6.5, hn=-.5, tune=dict(vol=-1.5, far=.55), tim=-11)
    ca = 'Bm | G | Em | F#7 | Bm | G | C#m7b5 | F#7 | Bm | G | D/F# | A | Em | F#7 | Bm | Bm'
    A1 = 'f#4:1 f#4:.5 e4 d4:2 | d4:1 d4:.5 c#4 b3:2, | g4:1 g4:.5 f#4 e4:2 | c#4:3 r:1 | f#4:1 f#4:.5 e4 d4:2 | b4:1 b4:.5 a4 g4:2, | e4:1 e4:.5 f#4 g4:2 | f#4:3 r:1'
    last = 'b4:1 b4:.5 a4 f#4:2 | g4:1 g4:.5 f#4 d4:2, | f#4:1 f#4:.5 g4 a4:2 | c#5:2 a4:1 r | b4:1 b4:.5 a4 g4:2 | f#4:1 e4:.5 d4 c#4:2, | b3:3 r:1 | r:4'; A = A1 + ' | ' + last
    def iron(p, v=0, full=False):
        s.arp('pno', p, '0 2 3 2 4 2 3 2', .5, 'b1', 'd4', 54 + v, ring=1.6); s.bass('db', p, 'R:3 5:1', 62 + v); s.drum(('kit', 'tom_l'), p, 'x.......x.x..... | x.......x.......', 50 + v)
        if full: s.drum(('kit2', 'shake_s'), p, 'x.o.x.o.', 38 + v); s.drum(('kit', 'frame_low'), p, '......x.......x.', 46 + v)
    i = s.part('Bm | G | Bm | F#7sus4', 'intro'); iron(i); s.pad(['t3', 't2'], i, 'b2', 'f#4', 42); s.mel('tub', i.at, 'f#4:4 | r:4 | r:4 | r:4', 42, lead=False)
    a = s.part(ca, 'A'); n = s.mel('hn', a.at, A, 80, ends=a.end); iron(a); s.pad(['t3', 't2'], a.sub(0, 8), 'b2', 'f#4', 40); s.pad(['vc', 'va', 'v2'], a.sub(8, 16), 'b2', 'd5', 42); s.answer('gl', n, 'f#5', 'e6', 'u u', rate=.5, vel=40, least=2.9)
    a2 = s.part('Bm | G | D/F# | A | Em | F#7 | Bm | Bm', 'A2'); n = s.mel('clar', a2.at, last, 80, ends=a2.end); s.mel('ob', a2.at, last, 64, lead=False); iron(a2, 2, True); s.pad(['vc', 'va', 'v2', 'v1'], a2, 'b2', 'd5', 46)
    # ---- B: a passage that goes up
    b = s.part('D | A/C# | Bm | F#m | G | D/F# | Em7 | A7 | D | A/C# | Bm | F#m | G | Em7 | C#m7b5 | F#7', 'B')
    B = '''d5:2 e5:1 f#5 | e5:3 r:1 | f#5:2 e5:1 d5 | c#5:3 r:1 | b4:2 d5 | f#5:2 d5, | e5:2 f#5:1 g5 | e5:3 r:1 |
           f#5:2 g5:1 a5 | a5:2 e5:1 r | d5:2 f#5:1 b5 | a5:3 r:1 | b5:2 a5:1 g5 | g5:2 e5, | e5:2 g5 | f#5:3 r:1'''
    s.mel('tune', b.at, B, 80, ends=b.end); s.tenor('cel', b, 'd3', 'd4', 62); s.arp('hp', b, '0 2 4 5 6 5 4 2', .5, 'a2', 'e5', 48); s.pad(['vc', 'va', 'v2'], b, 'a2', 'c#5', 46); s.bass('cb', b, 'R:4', 60); s.drum(('kit', 'tom_l'), b, 'x.......x.......', 44)
    q = s.part('Bm | Bm/A | G | F#7', 'between'); iron(q, -3); s.pad(['t3', 't2'], q, 'b2', 'f#4', 40); s.mel('vib', q.at, 'r:1 f#4 b4:2 | r:1 f#4 b4:2 | r:1 g4 b4:2 | a#4:3 r:1', 50, lead=False)
    # ---- C: face to face with the cold
    s.key('E', 'minor'); k = s.part('Em | C | Am | B7 | Em | C | F#m7b5 | B7 | Cmaj7 | G/B | Am7 | Em/G | F#m7b5 | Em | F#7sus4 | F#7', 'C')
    C = '''e3:2 g3:1 b3 | c4:3 r:1 | a3:2 b3:1 c4 | b3:3 r:1 | e3:2 g3:1 b3 | e4:3 r:1 | e4:2 c4:1 a3 | d#4:3 r:1 |
           e4:2 d4:1 c4 | d4:2 b3, | c4:2 b3:1 a3 | b3:3 r:1 | a3:2 c4:1 e4 | g4:2 e4, | c#4:2 b3 | a#3:3 r:1'''
    s.mel('cel', k.at, C, 84, ends=k.end); s.pad(['t2', 't1'], k.sub(0, 8), 'e4', 'g5', 40); s.pad(['va', 'v2', 'v1'], k.sub(8, 16), 'e4', 'g5', 46); s.arp('pno', k, '0 2 3 4 3 2 3 2', .5, 'e2', 'g4', 48, ring=2); s.bass('cb', k, 'R:4', 60); s.tenor('hn', k.sub(8, 16), 'b3', 'b4', 56, rate=4); s.mel('tim', k.at, 'e3:4 | r:4 | r:4 | b2:4 | e3:4 | r:4 | r:4 | b2:2 b2:1 b2:1 | r:4', 52, lead=False); s.drum(('kit', 'tom_l'), k.sub(8, 16), 'x.......x.x.....', 46)
    s.key('B', 'minor'); a3 = s.part(ca, 'A3'); s.mel('hn', a3.at, A, 88, ends=a3.end); s.mel('tune', a3.at, A, 62, up=12, lead=False); s.mel('clar', a3.at, A, 66, lead=False); iron(a3, 4, True); s.pad(['vc', 'va', 'v2', 'v1'], a3, 'b2', 'd5', 50); s.mel('tub', a3.at, 'f#4:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | f#4:4', 44, lead=False)
    o = s.part('Em | F#7 | Bm | Bm', 'out'); iron(o.sub(0, 3), -5); s.mel('clar', o.at, 'g4:1 g4:.5 f#4 e4:2 | c#4:3 r:1 | b3:4 | r:4', 60, lead=False); s.pad(['vc', 'va'], o.sub(0, 3), 'b2', 'f#4', 40); s.slow(o.bar(1), o.bar(3), .88); s.tempo(o.bar(3), 76)
    for p, db in ((i, -1.5), (a, -.4), (a2, .5), (b, .6), (q, -1.8), (k, 0), (a3, 1.2), (o, -1.2)): s.level(p.at, db); s.level(p.end - .5, db)
    return s

SONGS = ['far1', 'far2', 'far3', 'far4']
