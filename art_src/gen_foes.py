"""The islands' folk: poachers, goblins, raiders, trolls, cultists and the rest, built on the same sculpted figure as the townsfolk
(gen_humans.py) and given what makes each of them what it is: masks and war paint, pointed ears, horns, tusks, crests, crowns,
mushroom caps, tails, and the weapon in the hand.

REFERENCE: the same two-and-a-half-heads figure as the tamer, so that a poacher reads as a person gone wrong and not as another
kind of sprite. What marks an enemy at a glance is its head (a hood and a mask, a skull's sockets, a goblin's ears, a horned brow)
and what it carries, held clear of the body so its outline shows: a club with a heavy end, a spear taller than its bearer, a
staff with a lit orb, a bow, a scythe. The leaders stand a little taller than their folk; goblins a little shorter; trolls and
brutes broad. Two arms, two legs, two eyes; one weapon, in the leading hand; nothing floats.

Each sheet is 15 frames of 48 x 48 as the game expects them: idle 2, walk 4, wind-up, strike, hurt, second wind-up, second strike,
walking toward us 2, walking away 2. data/enemies.json keeps everything but each one's measured box."""
import os, sys, json, math
import numpy as np
from PIL import Image
from scipy import ndimage
from sculpt import *
import gen_humans as GH
from gen_humans import Fig, tone, TURN

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '../assets/creatures')
FRAMES = [(0, 'idle', 0), (0, 'idle', .5), (0, 'run', 0), (0, 'run', 1 / 6), (0, 'run', 3 / 6), (0, 'run', 4 / 6), (0, 'chan', 0), (0, 'atk', 0), (0, 'hurt', 0), (0, 'guard', 0), (0, 'atk', 1),
          (1, 'run', 0), (1, 'run', .5), (2, 'run', 0), (2, 'run', .5)]
src = open(os.path.join(HERE, 'gen_enemies.py')).read(); ns = {}
exec(src[src.index('WEAPONS = {'):src.index('def line(')], ns); exec(src[src.index('E = ['):src.index('DROPS = {')], ns)
WEAPONS = ns['WEAPONS']; E = ns['E']
BONE = '#f2ecdc'
BOOST = 1.12                                                # the folk grew with the townsfolk (gen_humans.SCALE), a little less: trolls and brutes are still the biggest things on two legs
import re as _re
GOBLINS = set(_re.findall(r"G\['(foe_\w+)'\]", open(os.path.join(HERE, 'goblin_tribes.py')).read()))

class Foe(Fig):
    def tail(s):
        if 'tail' in s.o.get('feats', ()):
            sw = math.sin(s.t * TAU) * 1.0 if s.pose == 'run' else 0.0
            s.m.chain([s.up(-2.6, .8), s.up(-5.6, -.4 + sw * .3), s.up(-8.2, -2.4 + sw), s.up(-9.8, -4.4 + sw * 1.6)], [1.7, 1.4, 1.0, .3], s.c['skin'])

    def marks(s):
        """What is worn on or grown from the head."""
        m, o, c, hd, Rh, hc = s.m, s.o, s.c, s.hd, s.Rh, s.hc; f = o.get('feats', ())
        if 'ears' in f:
            for z in (-1, 1): m.limb(hd(-.4, -.6, z * 5.4), hd(-2.0, 2.0, z * 9.0), 1.35, .2, c['skin'])
        if 'horns' in f:
            for z in (-1, 1): m.chain([hd(.6, 3.6, z * 3.8), hd(.2, 6.4, z * 5.2), hd(1.4, 8.8, z * 4.8)], [1.35, .95, .2], o.get('horncol', BONE))
        if 'tusks' in f and s.face != 2:
            for z in (-1, 1): m.limb(hd(4.0, -3.7, z * 2.2), hd(4.9, -1.5, z * 2.6), .7, .15, BONE)
        if 'crest' in f:
            for i, x in enumerate((3.2, 1.4, -.4, -2.2, -4.0)): m.limb(hd(x, 4.6 - abs(i - 1.6) * .25, 0), hd(x - .7, 8.2 - abs(i - 1.6) * .7, 0), 1.5, .4, o.get('crestcol', '#c0392b'))
        if 'crown' in f:
            col = o.get('crowncol', '#e8b230'); band = m.ell(hd(-.2, 2.9), (5.9, 1.1, 6.6), col, Rh)
            for i in range(8):
                an = i * TAU / 8 + .2; m.limb(hd(math.cos(an) * 5.5, 3.6, math.sin(an) * 6.2), hd(math.cos(an) * 5.8, 6.2, math.sin(an) * 6.5), .9, .2, col, band)
        if 'cap' in f:                                                 # a mushroom's cap, wide and spotted, with the pale gills under it
            col = o.get('capcol', '#c0392b'); cap = m.ell(hd(-.2, 2.2), (8.4, 5.6, 8.8), col, Rh, cut=(hc[1] + 2.6, None)); m.ell(hd(-.2, 2.7), (7.6, .7, 8.0), '#e8dcc0', Rh, part=cap)
            for (x, y, z) in ((2.5, 7.3, 2.0), (-2.0, 7.6, -2.4), (5.6, 5.4, -3.6), (-4.6, 5.8, 4.0), (1.0, 6.2, 6.4), (0.6, 6.0, -6.6), (6.6, 4.6, 2.6), (-6.6, 4.6, -1.0)):
                q, n = m.on(hd(-.2, 2.2), (8.4, 5.6, 8.8), Rh @ V(x, y, z), Rh); m.dot(q, n, '#f6f0e0', .6)
        if 'mask' in f and s.face != 2:                                # cloth over the nose and mouth
            m.ell(hd(.9, -3.0), (4.1, 2.9, 4.9), o.get('maskcol', '#3a3a46'), Rh, cut=(None, hc[1] - 1.9))
        if 'paint' in f and s.face != 2:                               # a stripe of war paint under each eye
            for z in (-1, 1):
                for k in (0, 1.0, 2.0):
                    q, n = m.on(hc, s.HR, Rh @ V(.80 if s.face else .62, -.26, z * (.50 if s.face else .78)), Rh); m.dot(q + V(0, -1.5, z * (k - .5)), n, o.get('paintcol', '#c0392b'))
        if 'skull' in f and s.face != 2:                               # sockets, a hole for the nose, and teeth
            for z in (-1, 1):
                q, n = m.on(hc, s.HR, Rh @ V(.80 if s.face else .62, -.26, z * (.50 if s.face else .78)), Rh)
                for (dy, dz) in ((1.5, 0), (1.5, 1.0), (.5, -1.0), (-.5, -1.0), (.5, 2.0), (-1.5, 0), (-1.5, 1.0)): m.dot(q + V(0, dy, z * dz), n, '#3a3040')
            for zz in (-1.6, 0, 1.6):
                q, n = m.on(hc, s.HR, Rh @ V(1, -.72, zz * .12), Rh); m.dot(q, n, '#3a3040')

    def weapon(s):
        """In the leading hand, held clear of the body."""
        m = s.m; w = WEAPONS[s.o.get('weapon', 'club')]; L = float(w[0]) * 1.45; shaft = w[1]; head = w[2]; kind = w[3]; H = s.hands[1] + (V(2.4, .6, .8) if s.pose in ('idle', 'run', 'guard', 'chan', 'hurt') else V(.6, 0, .4))      # carried clear of the body, so its outline shows
        d = {'idle': (.38, 1), 'run': (.5, 1), 'chan': (-.6, 1), 'atk': (1, .08) if s.t >= .5 else (-.55, 1), 'hurt': (.7, -.5), 'guard': (-.3, 1)}.get(s.pose, (.38, 1))
        if s.o.get('weapon') == 'bow' and s.pose in ('atk', 'chan', 'guard'): d = (.12, 1)
        u = unit(V(d[0], d[1], 0)); nrm = V(-u[1], u[0], 0); back = 2.2 if kind != 'bow' else L / 2
        reach = getattr(s, 'reach', None)                               # a long weapon thrust forward is gripped further up its shaft, so its point stays inside the frame
        if reach and kind != 'bow' and s.pose == 'atk' and s.t >= .5 and u[0] > .3: back += max(0.0, (H + u * (L - back))[0] + 2.9 - reach) / u[0]
        a = H - u * back; b = H + u * (L - back); pt = m.part()
        if kind == 'bow':                                              # an arc of wood, and the string
            pts = [a + (b - a) * i / 4 + nrm * (-2.6 * (1 - (2 * i / 4 - 1) ** 2)) + V(1.4, 0, 0) for i in range(5)]
            m.chain(pts, [.5, .7, .8, .7, .5], shaft, part=pt); m.limb(pts[0], pts[-1], .32, .32, head, pt); return
        m.limb(a, b, .8, .8, shaft, pt); m.limb(s.hands[1], H, 1.2, 1.1, s.c['skin'], pt)
        if kind == 'none': m.limb(H + u * 1.4, b, 1.2, .35, head, pt); m.ball(H + u * 1.2, 1.1, '#e8b230', part=pt)                    # a blade above a guard
        elif kind == 'knob': m.ell(b - u * 1.2, (2.1, 2.9, 2.0), head, euler(0, math.degrees(math.atan2(u[1], u[0])) - 90, 0), part=pt)
        elif kind == 'tip': m.limb(b - u * 3.0, b + u * 1.0, 1.4, .12, head, pt); m.ball(b - u * 3.0, 1.2, head, part=pt)
        elif kind == 'orb': m.ball(b + u * .6, 2.0, head, part=pt)
        elif kind == 'axe': m.ell(b - u * 1.8 + nrm * -2.0, (2.3, 2.1, .7), head, euler(0, math.degrees(math.atan2(u[1], u[0])), 0), part=pt)
        elif kind == 'hook': m.chain([b, b - u * .2 + nrm * -2.2, b - u * 1.8 + nrm * -4.2, b - u * 4.0 + nrm * -5.0], [.9, 1.0, .8, .15], head, part=pt)

def look_of(eid, tier, o):
    """An enemy's old description, as the new figure understands it."""
    f = o.get('feats', ()); col = dict(skin=o['skin'], hair=o['hair'], shirt=o['shirt'], legs=o['legs'], boot='#3a2c26', belt='#4a3628', trim=o.get('trim', '#c8a040'), coat=o.get('vest', o['shirt']))
    n = dict(col=col, feats=f, weapon=o.get('weapon', 'club'), neck=None, blush=o.get('blush', True) and not ('skull' in f or 'glow' in f), cape=o.get('cape'), hat=o.get('hat'), hatcol=o.get('hatcol'))
    for k in ('maskcol', 'paintcol', 'horncol', 'crestcol', 'crowncol', 'capcol'):
        if k in o: n[k] = o[k]
    n['outfit'] = 'robe' if o.get('skirt') else ('vest' if o.get('vest') else 'tunic')
    if o.get('skirt'): col['coat'] = o['skirt']
    if 'glow' in f: n['glow'] = o.get('glowcol', '#ffe040'); col['eye'] = n['glow']
    else: col['eye'] = '#3a2c30'
    n['hair'] = 'bald' if ('skull' in f or 'crest' in f or 'cap' in f or 'tail' in f or 'crown' in f) else ('messy' if ('ears' in f or 'horns' in f) else ('pony' if o.get('pony') else 'short'))
    big = ('troll' in eid or 'cinder' in eid or 'khan' in eid or 'warlord' in eid or 'ossuary' in eid)
    n['wide'] = 1.16 if big else 1.0; n['scale'] = (1.1 if tier >= 3 else 1.0) * (1.06 if big else 1.0) * (.9 if 'goblin' in eid else 1.0)
    return n

def frame(o, face, pose, t):
    f = Foe(o, pose, t, face); f.reach = 22.0 / (o.get('scale', 1.0) * BOOST); f.legs(); f.torso(); f.tail(); f.arms(); f.weapon(); f.head(); f.marks()
    if o.get('hat') != 'hood': f.hair(bool(o.get('hat')))
    f.hat()
    img, info = render(f.m, 48, 48, o.get('scale', 1.0) * BOOST, TURN[face], 0.0, (24.0, 45.5)); return img

if __name__ == '__main__':
    only = sys.argv[1:]; data = json.load(open(os.path.join(HERE, '../data/enemies.json'))); by = {d['id']: d for d in data}; bad = 0; rows = []
    for (eid, name, biome, tier, attack, element, hp, atk, spd, blurb, look) in E:
        if only and eid not in only and only != ['view']: continue
        if eid in GOBLINS: continue                                  # drawn by gen_goblins.py now: goblins and hobgoblins, not people
        o = look_of(eid, tier, look); sh = Image.new('RGBA', (48 * len(FRAMES), 48), (0, 0, 0, 0)); x0 = y0 = 48; x1 = y1 = 0
        for i, (face, pose, t) in enumerate(FRAMES):
            fr = frame(o, face, pose, t); sh.paste(fr, (i * 48, 0)); a = np.array(fr)[..., 3] > 0
            if a.any() and ndimage.label(a, structure=np.ones((3, 3)))[1] != 1: bad += 1; print('  floating piece:', eid, FRAMES[i])
            if a[0].any() or a[:, 0].any() or a[:, -1].any(): bad += 1; print('  cut off by its frame:', eid, FRAMES[i])
            if i < 2: bb = fr.getbbox(); x0 = min(x0, bb[0]); y0 = min(y0, bb[1]); x1 = max(x1, bb[2]); y1 = max(y1, bb[3])
        if only != ['view']: sh.save(f'{OUT}/{eid}.png'); by[eid]['box'] = [x0, y0, x1 - x0, y1 - y0]
        rows.append(sh)
    if only != ['view']: json.dump(data, open(os.path.join(HERE, '../data/enemies.json'), 'w'), indent=1)
    big = Image.new('RGBA', (48 * 15, 48 * len(rows)), (86, 120, 70, 255))
    for i, sh in enumerate(rows): big.alpha_composite(sh, (0, i * 48))
    big.resize((big.width * 3, big.height * 3), Image.NEAREST).convert('RGB').save('/tmp/foes.png'); print(len(rows), 'enemy folk drawn; frames with floating pieces:', bad)
