"""Inkhaven: the title, the town, the shop by morning, the shop with its doors open, the night, and the card table.
The Hero's Theme (up a third, a fifth and an octave, and down by steps) is whole in the title and the town, and looks in everywhere else."""
from score import Song, THEME, REPLY

def title():
    """The title screen. The Theme from a single clarinet to the whole orchestra, by way of E flat."""
    s = Song('title', 92, 4, 'C', 'major', seed=5, T=2.3, dark=1.05)
    s.band('clar fl ob hp gl hn hn2 cel vc va v2 v1 cb db tune tim kit4 tpt bn', hp=-7, tpt=dict(vol=-4, far=.6), kit4=-15, db=-9)
    i = s.part('C | Am7 | Fmaj7 | Gsus4 G | C | Am7 | Dm7 | G7sus4 G7', 'intro'); s.arp('hp', i, '0 2 3 4 5 4 3 2', .5, 'c3', 'e5', 58); s.mel('hn', i.at, 'e4:1 g4:1 c5:2 | b4:1 a4:1 e4:2, | r:4 | r:4 | r:4 | r:4', 66, lead=False); s.mel('fl', i.bar(2), 'r:1 a5:1 c6:2 | d6:2 b5:2 | g5:3 r:1', 58, lead=False); s.pad(['vc', 'va', 'v2'], i.sub(2, 8), 'c3', 'e5', 44); s.mel('ob', i.bar(4), 'e5:1 g5:1 c6:2 | b5:1 a5:1 e5:2, | f5:2 a5:2 | g5:3 r:1', 60, lead=False)
    ca = 'C | Am | F | G | C | Am | F G | C'; cb = 'Fmaj7 | C | Dm7 | G | Am7 | Fmaj7 | Dm7 G | C'
    A = 'e5:1 g5:1 c6:2 | b5:1 a5:1 e5:2, | f5:1 a5:1 c6:1 d6:1 | d6:2 b5:2, | e6:1.5 d6:.5 c6:2 | a5:1 c6:1 e6:2, | f6:1 e6:1 d6:1 b5:1 | c6:3 r:1'
    B = 'f5:2 e5:1 c5:1 | e5:2 c5:1 g4:1, | d5:1 c5:1 a4:1 f4:1 | g4:3 r:1 | e5:1 e5:.5 f5:.5 g5:2 | f5:1 e5:1 c5:2, | d5:1 f5:1 e5:1 d5:1 | c5:3 r:1'
    a = s.part(ca, 'A'); s.mel('clar', a.at, A, 80, up=-12, ends=a.end); s.arp('hp', a, '0 2 4 5 6 5 4 2', .5, 'c3', 'c6', 60); s.bass('db', a, 'R:2 5:2', 66); s.pad(['va', 'v2'], a, 'e3', 'c5', 40)
    a2 = s.part('C | Am | F | G | C/E | Am | F G | C C7', 'A2'); n = s.mel('fl', a2.at, A, 80, ends=a2.end); s.under('clar', n, vel=66, gap=(7, 13), want=-5); s.arp('hp', a2, '0 2 4 5 6 5 4 2', .5, 'c3', 'c6', 62); s.bass('db', a2, 'R:1.5 R:.5 5:1 a:1', 70); s.pad(['vc', 'va', 'v2', 'v1'], a2, 'c3', 'g5', 48); s.answer('gl', n, 'e6', 'c7', 'u u u', vel=46)
    b = s.part(cb, 'B'); n = s.mel('ob', b.at, B, 80, ends=b.end); s.mel('cel', b.at, 'a3:2 c4:2 | g3:2 e3:2, | f3:2 a3:2 | b3:1 a3:1 g3:1 d3:1, | c4:2 e4:2 | a3:2 f3:2, | a3:2 b3:2 | c4:3 r:1', 62, lead=False); s.arp('hp', b, '0 3 4 6 5 4 3 2', .5, 'c3', 'e6', 56); s.bass('db', b, 'R:3 5:1', 66); s.pad(['va', 'v2', 'v1'], b, 'g3', 'e5', 44); s.answer('fl', n, 'g5', 'd6', 'u u u', vel=54, least=2.9)
    a3 = s.part('C | Am | F | G | C/E | Am | F G | Cm', 'A3'); s.mel('tune', a3.at, A, 86, up=-12, ends=a3.end); s.mel('cel', a3.at, A, 70, up=-24, lead=False); s.mel('hn', a3.at, 'c4:2 g4:2 | a4:2 e4:2, | f4:2 a4:2 | b4:1 a4:1 g4:2, | g4:2 e4:2 | c4:2 a4:2, | a4:2 g4:2 | g4:3 r:1', 68, lead=False); s.pad(['vc', 'va', 'v2'], a3, 'c3', 'e5', 50); s.bass('cb', a3, 'R:2 5:2', 64); s.arp('hp', a3, '0 2 4 5 6 5 4 2', .5, 'c3', 'c6', 58); s.mel('tim', a3.at, 'c3:4 | r:4 | r:4 | g2:4 | c3:4 | r:4 | r:2 g2:.5 g2:.5 g2:1 | c3:4', 66, lead=False)
    # ---- the lift: a road that opens
    s.key('Eb', 'major'); k = s.part('Eb | Bb/D | Cm | Ab | Eb/G | Ab | Fm7 | Bb7 | Eb | Bb/D | Cm7 | Abmaj7 | Fm | Db | G7sus4 | G7', 'C')
    C1 = 'bb4:3 c5:1 | bb4:2 f4, | g4:3 ab4:1 | ab4:2 eb4, | g4:3 ab4:1 | c5:2 ab4, | ab4:2 c5 | bb4:3 r:1'
    C2 = 'bb5:3 c6:1 | bb5:2 f5, | g5:3 bb5:1 | c6:2 g5, | ab5:3 g5:1 | f5:2 ab5, | g5:2 f5 | d5:3 r:1'
    s.mel('hn', k.at, C1, 82, ends=k.bar(8)); s.mel('cel', k.at, C1, 62, up=-12, lead=False); s.mel('tune', k.bar(8), C2, 84, ends=k.end); s.tenor('cel', k.sub(8, 16), 'f3', 'f4', 66); s.pad(['vc', 'va', 'v2', 'v1'], k.sub(0, 8), 'bb2', 'f5', 46); s.pad(['vc', 'va', 'v2'], k.sub(8, 16), 'bb2', 'f5', 52); s.arp('hp', k, '0 2 3 4 5 4 3 2', .5, 'eb3', 'f5', 54); s.bass('cb', k, 'R:4', 62); s.hit('kit4', 'swell4', k.end, 74); s.mel('tim', k.bar(14), 'g2:1 r:2 g2:1 | g2:.5 g2:.5 g2:.5 g2:.5 g2:.5 g2:.5 g2:.5 g2:.5', 62, lead=False)
    # ---- home, everybody
    s.key('C', 'major'); a4 = s.part(ca, 'A4'); s.mel('tune', a4.at, A, 90, ends=a4.end); s.mel('tpt', a4.at, A, 74, up=-12, lead=False); s.mel('hn', a4.at, 'g4:2 e4:2 | c4:2 e4:2, | a4:2 f4:2 | d4:1 g4:1 b4:2, | c5:2 g4:2 | e4:2 a4:2, | c5:2 b4:1 g4:1 | e4:4', 74, lead=False); s.pad(['vc', 'va', 'v2', 'v1'], a4, 'c3', 'e5', 58); s.bass('cb', a4, 'R:2 5:2', 72); s.arp('hp', a4, '0 2 4 5 6 5 4 2', .5, 'c3', 'c6', 62); s.hit('kit4', 'cym', a4.at, 60); s.mel('tim', a4.at, 'c3:2 r:1 g2:1 | c3:4 | r:2 c3:2 | g2:3 g2:1 | c3:2 r:1 g2:1 | c3:4 | r:2 g2:1 g2:1 | c3:4', 70, lead=False); s.mel('gl', a4.at, 'c7:4 | r:4 | r:4 | b6:4 | r:4 | r:4 | r:4 | c7:4', 48, lead=False)
    b2 = s.part(cb, 'B2'); n = s.mel('tune', b2.at, B, 88, ends=b2.end); s.mel('fl', b2.at, B, 62, up=12, lead=False); s.mel('hn', b2.at, 'c5:2 a4:2 | g4:2 e4:2, | f4:2 a4:2 | b4:3 r:1 | c5:2 e4:2 | a4:2 f4:2, | a4:2 b4:2 | c5:3 r:1', 72, lead=False); s.pad(['vc', 'va', 'v2', 'v1'], b2, 'c3', 'e5', 54); s.bass('cb', b2, 'R:3 5:1', 70); s.arp('hp', b2, '0 3 4 6 5 4 3 2', .5, 'c3', 'e6', 60); s.hit('kit4', 'swell2', b2.end, 70)
    a5 = s.part('C | Am | F | G | C/E | Am | Dm7 G7 | C', 'A5'); s.mel('tune', a5.at, A, 92, ends=a5.end); s.mel('tpt', a5.at, A, 80, up=-12, lead=False); s.mel('hn', a5.at, 'g4:2 c5:2 | c5:2 a4:2, | a4:2 c5:2 | b4:3 g4:1, | g4:2 e4:2 | a4:2 c5:2, | a4:2 b4:2 | g4:4', 76, lead=False); s.mel('fl', a5.at, A, 68, lead=False); s.pad(['vc', 'va', 'v2', 'v1'], a5, 'c3', 'e5', 60); s.bass('cb', a5, 'R:2 5:1 a:1', 74); s.arp('hp', a5, '0 2 4 5 6 5 4 2', .5, 'c3', 'c6', 62); s.hit('kit4', 'cym', a5.at, 66); s.mel('tim', a5.at, 'c3:2 r:1 g2:1 | c3:4 | r:4 | g2:2 g2:1 g2:1 | c3:4 | r:4 | r:2 g2:.5 g2:.5 g2:1 | c3:4', 72, lead=False)
    o = s.part('Fmaj7 | C/E | Dm7 | G7sus4 | C | Am7 | Fmaj7 | C', 'out'); s.mel('clar', o.at, 'e4:2 a4 | g4:3 r:1 | f4:2 a4 | c5:2 d5, | e5:4 | r:4 | r:4 | r:4', 68, lead=False); s.mel('fl', o.bar(5), 'e5:1 g5 c6:2 | b5:1 a5 e5:2, | e5:3 r:1', 56, lead=False); s.arp('hp', o, '0 2 3 4 5 4 3 2', .5, 'c3', 'e5', 54); s.pad(['vc', 'va', 'v2'], o, 'c3', 'e5', 44); s.bass('db', o.sub(0, 5), 'R:4', 58); s.slow(o.bar(6), o.end, .84); s.tempo(o.end, 92); s.breathe(k, to=.95)
    for p, db in ((i, -2), (a, -2), (a2, -.5), (b, -1), (a3, .5), (k, -.5), (a4, 2), (b2, 1.5), (a5, 2.5), (o, -1.5)): s.level(p.at, db); s.level(p.end - 1, db)
    return s

def town():
    """Inkhaven by day: the Theme with a skip in its step, and a market square in E minor."""
    s = Song('town', 104, 4, 'G', 'major', seed=7, T=1.7, dark=1.0, wet=.9, swing=.07)
    s.band('gtr stk clar fl rec cel z1 z2 z3 db kit kit2 kit3 v1 v2 va vc mar gl bn', gtr=-7, stk=-9, bn=-4)
    ca = 'G | Em | C | D | G/B | Em | Am D7 | G'; cb = 'C | G/B | Am7 | D | Em7 | Cmaj7 | Am7 D7 | G'
    A = 'b4:1 d5 g5:1.5 g5:.5 | f#5:1.5 e5:.5 b4:2, | c5:1 e5 g5 a5 | a5:2 f#5:1.5 a5:.5, | b5:1.5 a5:.5 g5:1.5 d5:.5 | e5:1 g5 b5:2, | c6:1 b5 a5 f#5 | g5:3 r:1'
    B = 'c6:2 b5:1 g5 | b5:2 g5:1 d5, | a5:1 g5 e5 c5 | d5:3 r:1 | b5:1 b5:.5 c6 d6:2 | c6:1 b5 g5:2, | a5:1 c6 b5 a5 | g5:3 r:1'
    i = s.part('G | C/G | G | D7sus4 D7', 'intro'); s.strum('gtr', i, 'D . d u . u d u', vel=58); s.bass('db', i.sub(2, 4), 'R:2 5:2', 62); s.drum(('kit2', 'seeds_d'), i, 'xoxoxoxo', 50)
    a = s.part(ca, 'A'); s.mel('clar', a.at, A, 82, ends=a.end); s.strum('gtr', a, 'D . d u . u d u', vel=58); s.bass('db', a, 'R:2 5:1.5 a:.5', 72); s.drum(('kit2', 'seeds_d'), a, 'xoxoxoxo', 52)
    a2 = s.part(ca, 'A2'); n = s.mel('clar', a2.at, A, 84, ends=a2.end); s.under('rec', n, vel=64, gap=(7, 12), want=-5); s.strum('gtr', a2, 'D . d u . u d u', vel=60); s.bass('db', a2, 'R:1.5 R:.5 5:1 a:1', 74); s.chop(['z3', 'z2', 'z1'], a2, '..x...x.', vel=58, lo='g3', hi='g5'); s.drum(('kit2', 'seeds_d'), a2, 'xoxoxoxo', 54); s.drum(('kit', 'cajon_l'), a2, 'x....x..', 56); s.drum(('kit3', 'tamb'), a2, '..o...x.', 44)
    b = s.part(cb, 'B'); n = s.mel('fl', b.at, B, 80, ends=b.end); s.answer('mar', n, 'd5', 'b5', 'u u u', vel=56, least=2.9); s.strum('gtr', b, 'D . d u . u d u', vel=58); s.bass('db', b, 'R:2 5:2', 72); s.pad(['vc', 'va', 'v2'], b, 'g3', 'g5', 46); s.drum(('kit2', 'seeds_d'), b, 'xoxoxoxo', 52); s.drum(('kit', 'cajon_l'), b, 'x....x..', 54); s.mel('bn', b.at, 'c3:2 e3:2 | b2:2 d3:2, | c3:2 a2:2 | d3:1 f#3:1 a3:2, | g3:2 b3:2 | e3:2 c3:2, | a2:2 d3:2 | g2:3 r:1', 62, lead=False)
    a3 = s.part(ca, 'A3'); n = s.mel('rec', a3.at, A, 82, up=-12, ends=a3.end); s.mel('fl', a3.at, 'r:4 | r:2 b5:.5 a5:.5 g5:1 | r:4 | r:2 a5:.5 b5:.5 d6:1 | r:4 | r:2 g5:.5 a5:.5 b5:1 | r:4 | r:1 b5:.5 d6:.5 g6:2', 56, lead=False); s.chop(['z3', 'z2', 'z1'], a3, 'x.o.x.o.', vel=60, lo='g3', hi='g5'); s.bass('db', a3, 'R:1.5 R:.5 5:1 a:1', 74); s.drum(('kit2', 'seeds_d'), a3, 'xoxoxoxo', 54); s.drum(('kit', 'cajon_l'), a3, 'x....x..', 56); s.drum(('kit', 'rim'), a3, '..x...x.', 44)
    # ---- the market square
    k = s.part('Em | Em/D | C | G/B | Am | Em/G | F#m7b5 | B7 | Em | Em/D | C | G/B | Am | D | G | D7sus4 D7', 'C')
    C = '''e5:.5 f#5 g5:1 g5 e5 | f#5:.5 e5 d5:1 b4:2, | e5:.5 f#5 g5:1 g5 c6 | b5:.5 a5 g5:1 d5:2, | c5:.5 d5 e5:1 e5 a5 | g5:.5 f#5 e5:1 b4:2, | a4:.5 b4 c5:1 e5 c5 | b4:3 r:1 |
           e5:.5 f#5 g5:1 g5 e5 | f#5:.5 e5 d5:1 b4:2, | e5:.5 f#5 g5:1 g5 c6 | b5:.5 a5 g5:1 d5:2, | c6:.5 b5 a5:1 a5 e5 | f#5:.5 g5 a5:1 d5:2, | b5:2 g5 | a5:2 f#5'''
    n = s.mel('fl', k.at, C, 80, ends=k.end); s.strum('stk', k, 'D . u . D u . u', vel=58, lo='g3', hi='e5', n=3); s.bass('db', k, 'R:1 5:1 R:1 a:1', 72); s.tenor('cel', k.sub(8, 16), 'e3', 'e4', 62); s.chop(['z3', 'z2', 'z1'], k.sub(8, 16), '..x...x.', vel=56, lo='g3', hi='e5'); s.drum(('kit', 'frame_low'), k, 'x..x..x. | x..x.xx.', 58); s.drum(('kit3', 'tamb'), k, '..x...x.', 46); s.drum(('kit2', 'seeds_d'), k, 'xoxoxoxo', 50)
    # ---- a quiet corner: plucked strings and a marimba
    q = s.part('G | C/G | Em7 | D | G | Cmaj7 | Am7 | D7', 'between'); s.chop(['z3', 'z2', 'z1'], q, 'x..x..x.', vel=58, lo='g3', hi='e5'); s.mel('mar', q.at, 'r:1 d5:.5 b4 g4:2 | r:1 e5:.5 c5 g4:2 | r:1 d5:.5 b4 g4:2 | r:1 d5:.5 a4 f#4:2 | r:1 d5:.5 b4 g4:2 | r:1 e5:.5 c5 g4:2 | r:1 e5:.5 c5 a4:2 | r:1 f#5:.5 d5 c5:2', 62, lead=False); s.bass('db', q, 'R:3 5:1', 66); s.drum(('kit2', 'seeds_d'), q, 'x.o.x.o.', 48)
    b2 = s.part(cb, 'B2'); n = s.mel('cel', b2.at, B, 84, up=-24, ends=b2.end); s.strum('gtr', b2, 'D . d u . u d u', vel=58); s.bass('db', b2, 'R:2 5:2', 70); s.pad(['va', 'v2', 'v1'], b2, 'd4', 'b5', 46); s.answer('fl', n, 'd5', 'd6', 'u u u', vel=54, least=2.9); s.drum(('kit2', 'seeds_d'), b2, 'xoxoxoxo', 52); s.drum(('kit', 'cajon_l'), b2, 'x....x..', 54)
    a4 = s.part(ca, 'A4'); n = s.mel('clar', a4.at, A, 88, ends=a4.end); s.mel('fl', a4.at, A, 70, lead=False); s.under('rec', n, vel=66, gap=(7, 12), want=-5)
    b3 = s.part(cb, 'B3'); n2 = s.mel('fl', b3.at, B, 84, ends=b3.end); s.under('clar', n2, vel=72); s.answer('gl', n2, 'd6', 'd7', 'u u u', vel=46, least=2.9)
    a5 = s.part(ca, 'A5'); n = s.mel('clar', a5.at, A, 88, ends=a5.end); s.mel('fl', a5.at, A, 72, lead=False); s.under('rec', n, vel=66, gap=(7, 12), want=-5); s.tenor('cel', a5, 'e3', 'e4', 62)
    for p in (a4, b3, a5): s.strum('gtr', p, 'D . d u . u d u', vel=62); s.bass('db', p, 'R:1.5 R:.5 5:1 a:1', 76); s.chop(['z3', 'z2', 'z1'], p, '..x...x.', vel=62, lo='g3', hi='g5'); s.drum(('kit2', 'seeds_d'), p, 'xoxoxoxo', 56); s.drum(('kit', 'cajon_l'), p, 'x....x..', 60, fill='x..x.xxx'); s.drum(('kit3', 'tamb'), p, '..o...x.', 50); s.pad(['vc', 'va', 'v2', 'v1'], p, 'g3', 'd5', 42)
    o = s.part('C | G/B | Am7 D7 | G | G', 'out'); s.strum('gtr', o.sub(0, 4), 'D . d . . . d u', vel=54); s.mel('clar', o.at, 'e5:2 d5:1 c5 | d5:2 b4, | c5:1 a4 f#4:2 | g4:3 r:1 | r:4', 68, lead=False); s.bass('db', o.sub(0, 4), 'R:4', 62); s.mel('mar', o.bar(3), 'r:1 b4:.5 d5 g5:2', 54, lead=False); s.slow(o.bar(2), o.bar(4), .88); s.tempo(o.bar(4), 104)
    for p, db in ((i, -2), (a, -1), (a2, 0), (b, -.5), (a3, -.5), (k, 0), (q, -2.5), (b2, -.5), (a4, 1), (b3, 1), (a5, 1.8), (o, -1)): s.level(p.at, db); s.level(p.end - .5, db)
    return s

def shop():
    """The shop before it opens: ink, paper, and the lamp over the table. Guitar, clarinet and a little brush of seeds; the cellos think of something, and a window opens in B flat."""
    s = Song('shop', 92, 4, 'D', 'major', seed=21, T=1.6, dark=1.1, wet=.85, swing=.07)
    s.band('gtr clar fl vib kal cel vc va v2 v1 db kit kit2 gl mar', kal=-9)
    i = s.part('D | Gmaj7 | Em7 | A7sus4 A7', 'intro'); s.pick('gtr', i, 'B 3 2 4 b 3 2 4', vel=60); s.bass('db', i.sub(2, 4), 'R:2 5:2', 60); s.mel('vib', i.bar(2), 'r:2 b4:1 d5 | d5:2 c#5', 58, lead=False)
    ca = 'D | Gmaj7 | Em7 | A7 | D | Bm7 | Em7 A7 | D | D | Gmaj7 | Em7 | F#7 | Bm7 | G | Em7 A7 | D'
    A = '''f#4:.5 a4 d5:1.5 c#5:.5 b4:1 | b4:1.5 a4:.5 f#4:2, | g4:.5 b4 e5:1.5 d5:.5 b4:1 | c#5:3 r:1 | f#4:.5 a4 d5:1.5 c#5:.5 b4:1 | b4:1.5 a4:.5 f#4:2, | g4:1 b4 a4 c#5 | d5:3 r:1 |
           f#4:.5 a4 d5:1.5 c#5:.5 b4:1 | b4:1.5 a4:.5 f#4:2, | g4:.5 b4 e5:1.5 d5:.5 b4:1 | c#5:3 r:1 | d5:1.5 c#5:.5 b4:2 | b4:1.5 a4:.5 g4:2, | g4:1 b4 a4 c#5 | d5:3 r:1'''
    a = s.part(ca, 'A'); n = s.mel('clar', a.at, A, 80, ends=a.end); s.answer('kal', n, 'a4', 'a5', 'u u u', vel=52, least=2.9); s.pick('gtr', a, 'B 3 2 4 b 3 2 4', vel=60); s.bass('db', a, 'R:2 5:1.5 a:.5', 70); s.drum(('kit2', 'seeds_d'), a.sub(4, 16), 'xoxoxoxo', 50); s.drum(('kit', 'cajon_l'), a.sub(8, 16), 'x....x..', 52); s.drum(('kit', 'rim'), a.sub(8, 16), '..x...x.', 40)
    a2 = s.part(ca, 'A2'); n = s.mel('fl', a2.at, A, 78, up=12, ends=a2.end); s.under('clar', n, vel=66, gap=(7, 13), want=-5); s.pick('gtr', a2, 'B 3 2 4 b 3 2+4 3', vel=60); s.bass('db', a2, 'R:1.5 R:.5 5:1 a:1', 72); s.pad(['vc', 'va', 'v2'], a2, 'a3', 'f#5', 44); s.drum(('kit2', 'seeds_d'), a2, 'xoxoxoxo', 52); s.drum(('kit', 'cajon_l'), a2, 'x....x.. | x....xo.', 56); s.drum(('kit', 'rim'), a2, '..x...x.', 42); s.answer('vib', n, 'a4', 'f#5', 'u u u', vel=54, least=2.9)
    # ---- B: the cellos think it over
    b = s.part('Bm | F#m/A | G | D/F# | Em | Bm/D | C#m7b5 | F#7 | Bm | F#m/A | G | D/F# | Em7 | A7 | Dmaj7 | A7sus4 A7', 'B')
    B = '''b3:1.5 c#4:.5 d4:2 | c#4:1.5 b3:.5 a3:2, | b3:1.5 c#4:.5 d4:2 | f#4:3 r:1 | g4:1.5 f#4:.5 e4:2 | f#4:1.5 e4:.5 d4:2, | e4:1.5 d4:.5 c#4:1 b3 | a#3:3 r:1 |
           b3:1.5 c#4:.5 d4:2 | c#4:1.5 b3:.5 a3:2, | b3:1.5 d4:.5 g4:2 | f#4:3 r:1 | g4:1.5 f#4:.5 e4:2 | e4:1.5 d4:.5 c#4:2, | d4:2 a3 | d4:2 c#4'''
    n = s.mel('cel', b.at, B, 82, ends=b.end); s.pick('gtr', b, 'B 2 3 4 3 2 3 2', vel=56); s.bass('db', b, 'R:3 5:1', 66); s.pad(['va', 'v2', 'v1'], b, 'a3', 'd5', 42); s.drum(('kit2', 'seeds_d'), b, 'x.o.x.o.', 48); s.drum(('kit', 'cajon_l'), b.sub(8, 16), 'x.....x.', 50); s.answer('fl', n, 'a4', 'f#5', 'u u', rate=1, vel=54, least=2.9)
    # ---- between: thumb piano and guitar
    q = s.part('G | D/F# | Em7 | D | G | D/F# | Em7 | A7sus4 A7', 'between'); s.arp('kal', q, '. 1 0 1 3 . . .', .5, 'a4', 'b5', 60, bass=False); s.pick('gtr', q, 'B . 3 2 b . 4 2', vel=54); s.bass('db', q, 'R:4', 60); s.drum(('kit2', 'seeds_d'), q, 'x.o.x.o.', 46)
    # ---- C: a window opens
    s.key('Bb', 'major'); k = s.part('Bbmaj7 | F/A | Gm7 | Dm | Eb | Bb/D | Cm7 | F7 | Bbmaj7 | F/A | Gm7 | D7/F# | Eb | C7/E | F | A7sus4 A7', 'C')
    C = '''d5:3 f5:1 | c5:3 r:1 | bb4:3 d5:1 | a4:3 r:1 | g4:2 bb4 | d5:2 f5, | eb5:2 d5:1 c5 | c5:3 r:1 |
           d5:3 f5:1 | a5:3 r:1 | g5:3 f5:1 | d5:3 r:1 | eb5:2 g5 | g5:2 e5, | f5:2 a5 | g5:2 e5'''
    s.mel('fl', k.at, C, 78, ends=k.end); s.tenor('cel', k.sub(8, 16), 'f3', 'd4', 60); s.arp('vib', k, '0 1 2 3 4 3 2 1', .5, 'f3', 'd5', 54, ring=2.2, bass=False); s.pick('gtr', k.sub(8, 16), 'B 2 3 4 b 4 3 2', vel=52); s.bass('db', k, 'R:3 5:1', 66); s.pad(['vc', 'va', 'v2', 'v1'], k.sub(0, 8), 'bb2', 'd5', 46); s.pad(['va', 'v2', 'v1'], k.sub(8, 16), 'bb3', 'f5', 50); s.drum(('kit2', 'seeds_d'), k.sub(8, 16), 'xoxoxoxo', 48); s.drum(('kit', 'cajon_l'), k.sub(8, 16), 'x....x..', 50)
    s.key('D', 'major'); a3 = s.part(ca, 'A3'); n = s.mel('clar', a3.at, A, 86, ends=a3.end); s.mel('fl', a3.at, A, 66, up=12, lead=False); s.tenor('cel', a3, 'd3', 'd4', 62); s.pick('gtr', a3, 'B 3 2 4 b 3 2+4 3', vel=62); s.bass('db', a3, 'R:1.5 R:.5 5:1 a:1', 74); s.pad(['va', 'v2', 'v1'], a3, 'a3', 'f#5', 46); s.drum(('kit2', 'seeds_d'), a3, 'xoxoxoxo', 54); s.drum(('kit', 'cajon_l'), a3, 'x....x.. | x....xo.', 58, fill='x..x.xx.'); s.drum(('kit', 'rim'), a3, '..x...x.', 44); s.answer('gl', n, 'a5', 'f#6', 'u u u', vel=46, least=2.9, every=2, skip=1)
    o = s.part('Gmaj7 | D/F# | Em7 A7 | D | Gmaj7 | D', 'out'); s.pick('gtr', o, 'B 3 2 4 b 3 2 4', vel=54); s.mel('clar', o.at, 'b4:1.5 a4:.5 f#4:2 | a4:3 r:1 | g4:1 b4 a4 c#5 | d5:3 r:1', 64, lead=False); s.bass('db', o.sub(0, 4), 'R:4', 58); s.mel('vib', o.bar(4), 'r:1 b4 d5:2 | f#5:4', 52, lead=False); s.slow(o.bar(4), o.end, .88); s.tempo(o.end, 92)
    for p, db in ((i, -2), (a, -1), (a2, .3), (b, -.5), (q, -2), (k, -.5), (a3, 1.3), (o, -1.5)): s.level(p.at, db); s.level(p.end - .5, db)
    return s

def doors():
    """The doors are open: customers, coins, and somebody who can't decide. Written in G, played in E flat."""
    s = Song('open', 116, 4, 'G', 'major', seed=23, tp=-4, T=1.4, dark=1.0, wet=.8, swing=.06)
    s.band('clar fl bn gtr z1 z2 z3 mar xy vib db kit kit2 kit3 v1 v2 va vc gl cel', gtr=-8, xy=-10, bn=0)
    ca = 'G | C | G/B | Am7 D7 | G | C | Em A7 | D7 | G | C | B7 | Em | C | G/D E7 | A7 D7 | G'
    A = '''d5:1 b4:.5 d5 g5:1 d5 | e5:1 c5:.5 e5 g5:2, | d5:1 b4:.5 d5 g5:1 f#5 | e5:1 c5:.5 e5 d5:2, | d5:1 b4:.5 d5 g5:1 d5 | e5:1 c5:.5 e5 g5:2, | b5:1 g5:.5 b5 a5:1 g5 | f#5:2 r:2 |
           d5:1 b4:.5 d5 g5:1 d5 | e5:1 c5:.5 e5 g5:2, | f#5:1 d#5:.5 f#5 b5:1 a5 | g5:3 r:1 | g5:1 e5:.5 g5 c6:1 b5 | b5:1 a5 g#5:2, | a5:1 g5 f#5 e5 | g5:2 r:2'''
    def go(p, v=0, full=False):
        s.chop(['z3', 'z2', 'z1'], p, '..x...x.', vel=60 + v, lo='d3', hi='d5'); s.bass('db', p, 'R:1 5:1 R:1 a:1', 72 + v, short=False); s.drum(('kit2', 'seeds_d'), p, 'xoxoxoxo', 52 + v); s.drum(('kit', 'cajon_l'), p, 'x..x.... | x..x..x.', 56 + v); s.drum(('kit', 'rim'), p, '..x...x.', 44 + v)
        if full: s.strum('gtr', p, 'D . d u . u d u', vel=56 + v); s.drum(('kit3', 'tamb'), p, '..o...x.', 48 + v)
    i = s.part('G | C/G | G | Am7 D7', 'intro'); go(i); s.mel('xy', i.at, 'r:4 | r:2 e5:.5 g5 c6:1 | r:4 | r:2 f#5:.5 a5 d6:1', 56, lead=False)
    a = s.part(ca, 'A'); n = s.mel('clar', a.at, A, 82, ends=a.end); go(a); s.answer('mar', n, 'd4', 'd5', 'u u u', vel=56, least=2.9)
    a2 = s.part(ca, 'A2'); n = s.mel('fl', a2.at, A, 82, ends=a2.end); s.under('clar', n, vel=68); go(a2, 2, True); s.answer('xy', n, 'f#5', 'd6', 'u u u', vel=52, least=2.9); s.pad(['vc', 'va'], a2, 'd3', 'b4', 40)
    b = s.part('C | Cm6 | G/B | E7 | Am7 | D7 | G | G7 | C | Cm6 | G/B | E7 | A7 | A7 | Am7 | D7', 'B')
    B1 = 'e5:3 g5:1 | eb5:3 r:1 | d5:3 g5:1 | d5:3 r:1 | c5:3 e5:1 | a4:3 r:1 | b4:2 d5 | '; B = B1 + 'f5:3 r:1 | e5:3 g5:1 | eb5:3 r:1 | d5:3 g5:1 | b5:3 r:1 | a5:2 g5:1 e5 | c#5:3 r:1 | c5:2 e5 | d5:3 r:1'
    s.mel('fl', b.at, B, 80, ends=b.end); s.strum('gtr', b, 'D . d u . u d .', vel=54); s.bass('db', b, 'R:2 5:1 a:1', 70); s.pad(['vc', 'va', 'v2'], b, 'e3', 'd5', 44); s.drum(('kit2', 'seeds_d'), b, 'xoxoxoxo', 50); s.drum(('kit', 'cajon_l'), b, 'x....x..', 52); s.mel('mar', b.at, 'r:4 | r:2 g4:.5 a4:.5 c5:.5 eb5:.5 | r:4 | r:2 e4:.5 g#4:.5 b4:.5 d5:.5 | r:4 | r:2 a4:.5 c5:.5 f#5:.5 a5:.5 | r:4 | r:1 b4:.5 d5:.5 f5:.5 d5:.5 b4:.5 g4:.5 | r:4 | r:2 g4:.5 a4:.5 c5:.5 eb5:.5 | r:4 | r:2 e4:.5 g#4:.5 b4:.5 d5:.5 | r:4 | r:2 e4:.5 g4:.5 a4:.5 c#5:.5 | r:4 | r:2 d4:.5 f#4:.5 a4:.5 c5:.5', 58, lead=False)
    # ---- C: counting the stock, in E minor
    k = s.part('Em | B7/D# | Em/D | A7/C# | Cmaj7 | G/B | Am7 | B7 | Em | B7/D# | Em/D | A7/C# | Cmaj7 | Am7 | D7sus4 | D7', 'C')
    C0 = 'e4:1 e4:.5 f#4 g4:1 e4 | f#4:1 f#4:.5 g4 f#4:2, | g4:1 g4:.5 a4 b4:1 g4 | a4:1 a4:.5 b4 a4:2, | '
    C1 = C0 + 'g4:1 g4:.5 a4 b4:1 g4 | b4:1 a4:.5 g4 d4:2, | e4:1 e4:.5 g4 a4:1 g4 | f#4:3 r:1'; C2 = C0 + 'g4:1 g4:.5 a4 b4:1 g4 | a4:1 g4:.5 e4 c4:2, | d4:1 d4:.5 e4 g4:1 a4 | f#4:3 r:1'
    s.mel('bn', k.at, C1, 84, up=-12, ends=k.bar(8)); n = s.mel('clar', k.bar(8), C2, 80, up=12, ends=k.end); s.tenor('bn', k.sub(8, 16), 'b2', 'b3', 64); s.arp('mar', k, '0 2 1 3 2 1 3 2', .5, 'e4', 'b5', 54, bass=False); s.chop(['z3', 'z2', 'z1'], k, 'x...x...', vel=54, lo='d3', hi='d5'); s.bass('db', k, 'R:2 5:2', 68); s.drum(('kit', 'wood'), k, 'x.o.x.oo', 40); s.drum(('kit2', 'seeds_d'), k.sub(8, 16), 'xoxoxoxo', 48)
    # ---- a breather: bass, drums, and the xylophone talking to itself
    q = s.part('G | G | C | C | G | G | Am7 | D7', 'between'); go(q); s.mel('xy', q.at, 'g5:.5 r:.5 b5:.5 d6:.5 r:.5 b5:.5 g5:1 | r:4 | e5:.5 r:.5 g5:.5 c6:.5 r:.5 g5:.5 e5:1 | r:4 | d5:.5 r:.5 g5:.5 b5:.5 r:.5 d6:.5 b5:1 | r:4 | c5:.5 e5:.5 a5:.5 c6:.5 r:.5 a5:.5 e5:1 | f#5:.5 a5:.5 c6:1 a5:2', 60, lead=False); s.mel('bn', q.at, 'r:4 | r:1 g3:.5 b3:.5 d4:.5 b3:.5 g3:1 | r:4 | r:1 e3:.5 g3:.5 c4:.5 g3:.5 e3:1 | r:4 | r:1 b3:.5 d4:.5 g4:.5 d4:.5 b3:1 | r:4 | r:4', 66, lead=False)
    a3 = s.part(ca, 'A3'); n = s.mel('clar', a3.at, A, 88, ends=a3.end); s.mel('fl', a3.at, A, 70, lead=False); s.under('bn', n, vel=68, gap=(12, 20), want=-9); go(a3, 4, True); s.pad(['vc', 'va', 'v2'], a3, 'd3', 'd5', 42); s.answer('gl', n, 'b5', 'g6', 'u u u', vel=46, least=2.9)
    b2 = s.part('C | Cm6 | G/B | E7 | Am7 | D7 | G | D7sus4 D7', 'B2'); s.mel('cel', b2.at, B1 + 'c5:2 a4', 80, up=-12, ends=b2.end); s.pad(['va', 'v2', 'v1'], b2, 'd4', 'd5', 44); s.strum('gtr', b2, 'D . d u . u d .', vel=54); s.bass('db', b2, 'R:2 5:1 a:1', 68); s.drum(('kit2', 'seeds_d'), b2, 'xoxoxoxo', 50)
    last = 'd5:1 b4:.5 d5 g5:1 d5 | e5:1 c5:.5 e5 g5:2, | d5:1 b4:.5 d5 g5:1 f#5 | e5:1 c5:.5 e5 d5:2, | d5:1 b4:.5 d5 g5:1 d5 | e5:1 c5:.5 e5 g5:2, | a5:1 g5 f#5 e5 | g5:3 r:1'
    a4 = s.part('G | C | G/B | Am7 D7 | G | C | A7 D7 | G', 'A4'); s.mel('fl', a4.at, last, 84, ends=a4.end); s.mel('xy', a4.at, last, 54, lead=False); go(a4, 3, True)
    o = s.part('C | G/B | Am7 D7 | G', 'out'); s.chop(['z3', 'z2', 'z1'], o, '..x...x.', vel=54, lo='d3', hi='d5'); s.bass('db', o, 'R:2 5:2', 64); s.mel('clar', o.at, 'g5:1 e5:.5 g5 e5:2, | d5:1 b4:.5 d5 b4:2, | c5:1 a4:.5 c5 a4:1 f#4 | g4:2 r:2', 68, lead=False)
    for p, db in ((i, -1.5), (a, -.5), (a2, .5), (b, -.3), (k, -1), (q, -1.5), (a3, 1.2), (b2, -.3), (a4, 1), (o, -1)): s.level(p.at, db); s.level(p.end - .5, db)
    return s

def night():
    """After closing. The Theme half remembered, by a lamp, in A minor."""
    s = Song('night', 66, 4, 'A', 'minor', seed=3, T=2.6, dark=1.15, wet=1.1)
    s.band('vib kal clar cel fl vc va v2 v1 cb hp gtr pno', vib=dict(vol=-7, far=.45), gtr=-8, pno=-9)
    ca = 'Am | Fmaj7 | Dm7 | Em7 | Am | Fmaj7 | Dm7 Em7 | Am | Dm7 | Am/C | Bm7b5 | Em7 | Fmaj7 | Dm7 | Em7 | Am'
    half = '3:1 5 8:2 | 7:1 6 3 r | 4:1 6 8 9 | 9:2 7:1 r | 10:1.5 9:.5 8:2 | 6:1 8 10 r | 11:1 10 9 7 | 8:3 r:1'; A = s.steps(half + ' | ' + REPLY, 'a3')
    i = s.part('Am9 | Fmaj7 | Am9 | E7sus4 E7', 'intro'); s.arp('vib', i, '0 2 3 4 5 4 3 2', .5, 'a3', 'c5', 56, ring=2.4, bass=False); s.pad(['vc', 'va'], i, 'a2', 'e4', 40)
    a = s.part(ca, 'A'); n = s.mel('clar', a.at, A, 74, ends=a.end); s.arp('vib', a, '0 1 2 3 4 3 2 1', .5, 'f3', 'c5', 54, ring=2.2, bass=False); s.bass('cb', a, 'R:4', 54); s.pad(['vc', 'va', 'v2'], a.sub(8, 16), 'c3', 'a4', 42); s.answer('kal', n, 'a4', 'a5', 'u u u', vel=50, least=2.9)
    b = s.part('Fmaj7 | G6 | Em7 | Am7 | Dm7 | G7 | Cmaj7 | E7/B | Am | Em/G | Fmaj7 | C/E | Dm7 | Bm7b5 | E7sus4 | E7', 'B')
    s.mel('cel', b.at, 'a3:3 c4:1 | b3:3 r:1 | g3:3 b3:1 | a3:3 r:1 | f3:2 a3:1 c4 | b3:2 g3, | g3:2 c4 | b3:3 r:1', 78, ends=b.bar(8)); s.mel('fl', b.bar(8), 'e5:3 c5:1 | b4:3 r:1 | c5:3 a4:1 | g4:3 r:1 | a4:2 c5:1 d5 | d5:2 b4, | a4:2 b4 | g#4:3 r:1', 72, ends=b.end); s.tenor('cel', b.sub(8, 16), 'e3', 'd4', 56); s.arp('hp', b, '0 2 3 4 5 4 3 2', .5, 'a2', 'c5', 50); s.pad(['va', 'v2', 'v1'], b, 'g3', 'c5', 44); s.bass('cb', b, 'R:4', 56)
    # ---- a light in a window across the street: the Theme in C, on the guitar
    k = s.part('C | Am7 | Fmaj7 | G | C/E | Am7 | Dm7 G7 | C', 'C'); s.pick('gtr', k, 'B 2 3 2 b 2 3 2', vel=52); s.mel('kal', k.at, s.steps(THEME, 'c5'), 60, lead=False); s.mel('clar', k.at, 'g4:4 | e4:3 r:1 | a4:4 | g4:3 r:1 | g4:4 | a4:3 r:1 | a4:2 b4 | g4:3 r:1', 52, lead=False)
    a2 = s.part('Am | Fmaj7 | Dm7 | Em7 | Am | Fmaj7 | Dm7 Em7 | Am', 'A2'); n = s.mel('clar', a2.at, s.steps(half, 'a3'), 76, ends=a2.end); s.tenor('cel', a2, 'e3', 'c4', 58); s.arp('vib', a2, '0 1 2 3 4 3 2 1', .5, 'f3', 'c5', 54, ring=2.2, bass=False); s.pad(['va', 'v2', 'v1'], a2, 'g3', 'c5', 44); s.bass('cb', a2, 'R:4', 56)
    o = s.part('Fmaj7 | Am/E | Fmaj7 | E7sus4 E7 | Am9 | Am', 'out'); s.arp('vib', o, '0 2 3 4 5 4 3 2', .5, 'a3', 'c5', 50, ring=2.4, bass=False); s.pad(['vc', 'va', 'v2'], o.sub(0, 5), 'a2', 'a4', 40); s.mel('fl', o.at, 'e5:3 c5:1 | a4:3 r:1 | c5:3 a4:1 | b4:2 g#4, | a4:4 | r:4', 56, lead=False); s.bass('cb', o.sub(0, 5), 'R:4', 50); s.slow(o.bar(4), o.end, .86); s.tempo(o.end, 66); s.breathe(b, k, to=.95)
    for p, db in ((i, -2), (a, -.5), (b, .5), (k, -1.5), (a2, .5), (o, -1.5)): s.level(p.at, db); s.level(p.end - .5, db)
    return s

def ring():
    """Across the card table: nerves, and a grin. Claves and plucked strings, a clarinet that bluffs, and a trumpet that calls it."""
    s = Song('ring', 124, 4, 'D', 'major', seed=29, T=1.5, dark=1.0, wet=.8, swing=.05)
    s.band('clar fl bn mar xy z1 z2 z3 db kit kit2 kit3 tpt v1 v2 va vc cel hns s2 s3 tim gtr', tpt=dict(vol=-2, far=.42), bn=0, gtr=-8)
    ca = 'D | Bm7 | G | A7 | D/F# | Bm7 | G A7 | D | G | D/F# | Em7 | A7 | Bm7 | G | Em7 A7 | D'      # the Theme with a grin: long notes become repeated ones
    T1 = '3:1 5 8:.75 8:.25 8:1 | 7:1 6 3:2, | 4:1 6 8 9 | 9:.75 9:.25 9:1 7:2, | 10:1.5 9:.5 8:.75 8:.25 8:1 | 6:1 8 10:2, | 11:1 10 9 7 | 8:2 r:2'
    T2 = '11:.75 11:.25 11:1 10 8 | 10:.75 10:.25 10:1 8 5, | 9:1 8 6 4 | 5:2 r:2 | 10:1 10:.5 11 12:2 | 11:1 10 8:2, | 9:1 11 10 9 | 8:2 r:2'; T1, T2 = s.steps(T1, 'd4'), s.steps(T2, 'd4'); A = T1 + ' | ' + T2
    def vamp(p, v=0, full=False):
        s.bass('db', p, 'R:1.5 5:.5 R:1 a:1', 74 + v); s.chop(['z3', 'z2', 'z1'], p, '..x.x..x', vel=60 + v, lo='d3', hi='e5'); s.drum(('kit', 'claves'), p, 'x..x..x...x.x...', 36 + v); s.drum(('kit2', 'shake_d'), p, 'xoxoxoxoxoxoxoxo', 48 + v); s.drum(('kit', 'cajon_l'), p, 'x.......x.x.....', 60 + v)
        if full: s.drum(('kit3', 'tamb'), p, '....x.......x...', 50 + v); s.drum(('kit', 'conga_h'), p, '..x..x....x..x.x', 46 + v)
    i = s.part('D | D | G/D | A7', 'intro'); vamp(i); s.mel('mar', i.at, 'r:4 | a4:.5 r:.5 a4:.5 d5:.5 r:.5 a4:.5 f#4:1 | r:4 | c#5:.5 r:.5 c#5:.5 e5:.5 r:.5 g5:.5 e5:1', 62, lead=False)
    a = s.part(ca, 'A'); n = s.mel('clar', a.at, A, 84, ends=a.end); vamp(a); s.answer('mar', n, 'a4', 'a5', 'u u u', vel=58, least=2.9)
    a2 = s.part(ca, 'A2'); n = s.mel('fl', a2.at, A, 82, ends=a2.end); s.under('clar', n, vel=66); vamp(a2, 2, True); s.pad(['vc', 'va'], a2, 'd3', 'b4', 40); s.answer('xy', n, 'a5', 'a6', 'u u u', vel=52, least=2.9)
    # ---- B: a card held back
    b = s.part('Bm | Bm/A | G | F#7 | Bm | Bm/A | E7/G# | F#7 | G | A | F#m | Bm | Em7 | G/A | A7 | A7', 'B')
    B1 = 'b3:1 b3:.5 c#4 d4:2 | c#4:1 b3 a3:2, | b3:1 b3:.5 c#4 d4:2 | c#4:1 a#3 f#3:2, | b3:1 b3:.5 c#4 d4:2 | f#4:1 e4 d4:2, | e4:1 d4 b3 g#3 | a#3:2 r:2'
    B2 = 'b4:1 b4:.5 c#5 d5:2 | c#5:1 c#5:.5 d5 e5:2, | f#5:1 e5 c#5:2 | d5:1 c#5 b4:2, | b4:1 b4:.5 c#5 d5:2 | d5:1 d5:.5 e5 g5:2, | g5:1 e5 c#5:2 | e5:2 r:2'
    s.mel('bn', b.at, B1, 86, ends=b.bar(8)); s.mel('tpt', b.bar(8), B2, 80, up=-12, lead=False); s.mel('clar', b.bar(8), B2, 76, ends=b.end); s.arp('mar', b.sub(0, 8), '0 2 1 3 2 1 3 1', .5, 'f#4', 'b5', 54, bass=False); s.bass('db', b, 'R:1 5:1 R:1 a:1', 72); s.drum(('kit', 'wood'), b.sub(0, 8), 'x...x.x.', 40); s.drum(('kit2', 'shake_d'), b, 'xoxoxoxoxoxoxoxo', 46); s.drum(('kit', 'cajon_l'), b.sub(8, 16), 'x.....x.x.......', 58); s.chop(['hns', 'hns'], b.sub(8, 16), '....x..x', vel=58, lo='a3', hi='e5'); s.pad(['vc', 'va', 'v2', 'v1'], b.sub(8, 16), 'd3', 'e5', 48)
    # ---- the table goes quiet
    q = s.part('D | D | C | C | G/B | G/B | A7sus4 | A7', 'between'); s.bass('db', q, 'R:1.5 5:.5 R:1 a:1', 70); s.drum(('kit', 'claves'), q, 'x..x..x...x.x...', 36); s.drum(('kit', 'fingers'), q, '....x.......x...', 46); s.mel('z1', q.at, 'a4:.5 r:.5 d5:.5 f#5:.5 r:.5 e5:.5 d5:1 | r:4 | g4:.5 r:.5 c5:.5 e5:.5 r:.5 d5:.5 c5:1 | r:4 | g4:.5 r:.5 b4:.5 d5:.5 r:.5 g5:.5 d5:1 | r:4 | e5:1 d5:1 e5:1 a4:1 | c#5:1 e5:1 g5:1 r:1', 68, lead=False); s.mel('z3', q.at, 'r:4 | r:1 d3:.5 a3:.5 r:.5 f#3:.5 d3:1 | r:4 | r:1 c3:.5 g3:.5 r:.5 e3:.5 c3:1 | r:4 | r:1 b2:.5 g3:.5 r:.5 d3:.5 b2:1 | a2:1 r:3 | a2:1 r:3', 70, lead=False)
    # ---- C: the play that wins it, in F
    s.key('F', 'major'); k = s.part('F | C/E | Dm7 | Bb | F/A | Gm7 | C7 | F | F | C/E | Dm7 | Bb | Gm7 | Bbm6 | F/C | A7', 'C')
    C = '''f5:1.5 g5:.5 a5:2 | g5:1.5 f5:.5 e5:2, | f5:1.5 e5:.5 d5:1 c5 | d5:3 r:1 | c5:1.5 d5:.5 f5:2 | g5:1.5 f5:.5 d5:2, | e5:1.5 f5:.5 g5:1 bb5 | a5:3 r:1 |
           f5:1.5 g5:.5 a5:2 | g5:1.5 f5:.5 e5:2, | f5:1.5 e5:.5 d5:1 c5 | d5:3 r:1 | bb5:1.5 a5:.5 g5:2 | g5:1.5 f5:.5 db5:2, | c5:1.5 d5:.5 f5:2 | e5:2 c#5'''
    n = s.mel('fl', k.at, C, 84, ends=k.end); s.tenor('cel', k, 'f3', 'e4', 64); s.strum('gtr', k, 'D . d u . u d u', vel=56); s.bass('db', k, 'R:2 5:1 a:1', 72); s.pad(['va', 'v2', 'v1'], k, 'a3', 'f5', 46); s.drum(('kit2', 'shake_d'), k, 'xoxoxoxoxoxoxoxo', 48); s.drum(('kit', 'cajon_l'), k, 'x.....x...x.....', 58); s.drum(('kit3', 'tamb'), k.sub(8, 16), '....x.......x...', 48); s.under('clar', n, vel=62)
    s.key('D', 'major'); a3 = s.part(ca, 'A3'); n = s.mel('clar', a3.at, A, 88, ends=a3.end); s.mel('xy', a3.at, A, 56, up=12, lead=False); s.answer('tpt', n, 'f#4', 'd5', 'u u u', vel=64, least=2.9); vamp(a3, 4, True); s.pad(['vc', 'va', 'v2', 'v1'], a3, 'd3', 'f#5', 46)
    b3 = s.part('G | A | F#m | Bm | Em7 | G/A | A7 | A7', 'B3'); s.mel('tpt', b3.at, B2, 82, up=-12, lead=False); s.mel('clar', b3.at, B2, 78, ends=b3.end); s.tenor('bn', b3, 'e3', 'e4', 66); s.chop(['hns', 'hns'], b3, '....x..x', vel=58, lo='a3', hi='e5'); s.bass('db', b3, 'R:1 5:1 R:1 a:1', 74); s.pad(['vc', 'va', 'v2', 'v1'], b3, 'd3', 'e5', 50); s.drum(('kit2', 'shake_d'), b3, 'xoxoxoxoxoxoxoxo', 48); s.drum(('kit', 'cajon_l'), b3, 'x.....x.x.......', 60)
    a4 = s.part('G | D/F# | Em7 | A7 | Bm7 | G | Em7 A7 | D', 'A4'); s.mel('clar', a4.at, T2, 90, ends=a4.end); s.mel('fl', a4.at, T2, 72, lead=False); s.mel('xy', a4.at, T2, 58, up=12, lead=False); vamp(a4, 5, True); s.pad(['vc', 'va', 'v2', 'v1'], a4, 'd3', 'f#5', 48)
    o = s.part('G | D/F# | Em7 A7 | D', 'out'); vamp(o, -4); s.mel('mar', o.at, 'd5:.5 r:.5 b4:.5 d5:.5 r:.5 g5:.5 d5:1 | a4:.5 r:.5 f#4:.5 a4:.5 r:.5 d5:.5 a4:1 | g4:.5 b4:.5 e5:1 c#5:.5 e5:.5 a4:1 | d5:1 r:3', 62, lead=False)
    for p, db in ((i, -1.5), (a, -.5), (a2, .5), (b, -.3), (b.sub(8, 16), .5), (q, -2), (k, .5), (a3, 1.3), (b3, .8), (a4, 1.8), (o, -1)): s.level(p.at, db); s.level(p.end - .5, db)
    return s

SONGS = ['title', 'town', 'shop', 'doors', 'night', 'ring']
