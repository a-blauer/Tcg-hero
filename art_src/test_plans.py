import sys
from forge import *
from plans import *
pal = dict(body='#8a6a4a', belly='#d9c39a', acc='#e8e0c8', feat='#5a7a3c', pat='#4a3626', eye='#1b1524')
tests = [
 ('quad', dict(bl=11, bh=6.5, leg=9, lt=1.7, neck=5, head=5, snout=4, ears='point', ear=5, tail='bushy', tail_sz=7, pattern='saddle')),
 ('quad', dict(bl=12, bh=8, leg=6, lt=2.2, neck=3, neck_ang=10, head=6, snout=4, snout_h=.6, tusk=True, ears='point', ear=3, tail='whip', tail_sz=4, back='mane', feet='hoof')),
 ('quad', dict(bl=10, bh=6, leg=12, lt=1.4, neck=8, neck_ang=60, head=4.5, snout=4, horns='antler', horn=7, ears='point', ear=3, tail='stub', tail_sz=4, feet='hoof', chest=True)),
 ('quad', dict(bl=12, bh=7, leg=4, lt=2.0, neck=4, neck_ang=5, head=4.5, snout=3, back='shell', tail='stub', tail_sz=3, feet='claw')),
 ('biped', dict(tw=6, th=8, leg=7, lt=1.8, head=6, snout=2, ears='long', ear=6, tail='stub', arm=6)),
 ('biped', dict(tw=7, th=7, leg=9, lt=1.9, head=5, snout=5, lean=35, tail='whip', tail_sz=9, arm=4, claws=True, back='spikes', feet='claw', neck=4, neck_ang=50, eye='angry')),
 ('bird', dict(bl=8, bh=6.5, leg=6, head=4.5, snout=1, beak=True, tail='fan')),
 ('serpent', dict(head=4.5, snout=3, hood=True, eye='slit')),
 ('blob', dict(r=12, core=True)),
 ('bug', dict(head=3.5, snout=0, mandible=True, eye='dot')),
 ('bug', dict(head=3.5, snout=0, stinger=True, pincer=True, shell=False, legs=4, antenna=False)),
 ('crab', dict(claw_r=1.4)),
 ('floater', dict(style='jelly', core=True)),
 ('floater', dict(style='wisp')),
 ('floater', dict(style='eye')),
 ('frog', dict(head=6, throat=True)),
 ('golem', dict(head=4, shoulder='crystal')),
 ('shroom', dict(style='cap')),
 ('shroom', dict(style='cactus')),
 ('shroom', dict(style='flower')),
 ('shroom', dict(style='stump', horns='antler')),
 ('seal', dict(head=5, snout=3, tusk=True)),
]
SZ = int(sys.argv[1]) if len(sys.argv) > 1 else 48
rows = []
for plan, P in tests:
    fr = []
    for kind, t in (('idle', 0), ('walk', .25), ('walk', .75)):
        im = draw(plan, SZ, pal, P, kind, t); fr.append(im)
        n = components(im)
        if n != 1: print('FLOATING', plan, kind, t, n)
    rows.append(sheet(fr))
W = rows[0].width; half = (len(rows) + 1) // 2
big = Image.new('RGBA', (W * 2, SZ * half))
for i, r in enumerate(rows): big.paste(r, ((i // half) * W, (i % half) * SZ))
preview(big, 3).save('/tmp/plans.png')
