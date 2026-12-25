#!/usr/bin/env python3
"""1.18.0: each zone's people have a mark of their own. The halls of six zones wore a carved goblin's face on the gable and every village a goblin's
totem, whoever lived there; now the face over the door and the faces on the totem are theirs: a goat's skull in Thornwood, a pumpkin in Emberleaf
Vale, a fish on the Saltwind Coast, a toad in Mirefen, a mushroom in Sporehollow, a horse on the Windsteppe, a jackal in the Sunscorch, a skull in the
Barrens, a horned imp in Emberfall, a cut stone in the Glimmer Highlands, a troll in Frostreach.
    python3 art280_clans.py [look]      changes the halls' own cells of assets/world/props.png and adds totem_<zone>. Safe to run again."""
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from art170_kit2 import RAMPS, rgb
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'
def col(c): r, i = c.split(':'); return rgb(RAMPS[r][int(i)]) + (255,)
# . nothing  # the dark of an eye or a mouth  o the dark edge
MARK = {
    'forest': (dict(h='bark_pale:2', H='bark_pale:4', d='bark_pale:0', w='marble:3', W='marble:4', s='marble:1', e='cloth_red:3'), '''
..hhh.......hhh..
.hHd.........dHh.
hH..hh.....hh..Hh
hd...HhwwwhH...dh
hH....wWWWw....Hh
.hh..wWWWWWw..hh.
..d.wWeWWWeWw.d..
....wW#WWW#Ws....
.....wWWWWws.....
......wW#ws......
......ws#ss......
.......sss.......'''),
    'autumn': (dict(o='leaf_autumn:1', O='leaf_autumn:2', P='leaf_autumn:3', p='leaf_autumn:4', g='leaf:2', y='fire:5', Y='fire:4'), '''
........gg.......
.......gg........
....oOOggOOoo....
..oOPpPOPpPOOoo..
.oOPpPOOPpPPOOOo.
.oPpyyOPPOyyPPOo.
.oPpyyyPPyyyPPOo.
.oPPPPPPyPPPPPOo.
.oPyyPPPPPPPyyOo.
.oOPyYyYyYyYyOOo.
..oOOyYyYyYyOoo..
....ooooooooo....'''),
    'coast': (dict(f='petal_red:2', F='petal_red:3', t='water_teal:2', T='water_teal:4', L='water_teal:6', w='petal_white:4', b='foam:2', r='cloth_red:1'), '''
.......FFF.......
......fFFFf......
FF...tTLLLTt...FF
.FF.tTLLLLLTt.FF.
fFFtTwwTLTwwTtFFf
.fFtTw#TLTw#TtFf.
fFFtTwwTLTwwTtFFf
.FF.tTTTTTTTt.FF.
FF..tbbbbbbbt..FF
.....rr###rr.....
.....tb###bt.....
......ttttt......'''),
    'swamp': (dict(g='grass_swamp:2', G='grass_swamp:4', L='grass_swamp:6', y='magic_gold:3', Y='magic_gold:4', b='wheat:4', B='wheat:3', r='cloth_red:1'), '''
..ggg.......ggg..
.gLGGg.....gGGLg.
gLyYyGgggggGyYyLg
gGY##YLLLLLY##YGg
.gyYyLLLLLLLyYyg.
.gGGLLLgLgLLLGGg.
gGLLLLLLLLLLLLLGg
gr#############rg
gBr###########rBg
.gBbbbbbbbbbbbBg.
..gBBbbbbbbbBBg..
....ggggggggg....'''),
    'fungal': (dict(r='petal_red:1', R='petal_red:2', P='petal_red:3', w='cloth_white:4', s='fur_cream:2', S='fur_cream:4'), '''
.....rRRRRRr.....
...rRRPPPPPRRr...
..rRPwwPPPPPPRr..
.rRPPwwPPPwwPPRr.
rRPPPPPPPPwwPPPRr
rRPwPPPwwPPPPwPRr
rRRRRRRwwRRRRRRRr
.rrrsSSSSSSSsrrr.
....sS#SSS#Ss....
....sS#SSS#Ss....
....ssSS#SSss....
.....sssssss.....'''),
    'steppe': (dict(b='bark:1', B='bark:3', L='bark:4', m='hair_black:2', M='hair_black:3', w='cloth_white:3', g='gold:3'), '''
....BB..mm..BB...
....BbB.mM.BbB...
....bBBmMMmBBb...
.....bBBmMBBb....
....bBBBwmBBBb...
....b#BBwwBB#b...
....bBBBwwBBBb...
....gggBwwBggg...
.....bLLwwLLb....
.....bL#LL#Lb....
.....bLLLLLLb....
......bbbbbb.....'''),
    'desert': (dict(k='coal:1', K='coal:2', L='coal:4', g='gold:3', G='gold:4', y='magic_gold:4', t='cloth_teal:3'), '''
...kK.......Kk...
...kKK.....KKk...
...kLKk...kKLk...
...kLKKk.kKKLk...
..ggkKKKKKKKkgg..
..tgKKgKKKgKKgt..
..ggKyyKKKyyKgg..
..tgkKKKLKKKkgt..
..gg.kKKLKKk.gg..
..tg..kKLKk..gt..
..gg..k###k..gg..
.......kkk.......'''),
    'barrens': (dict(w='marble:3', W='marble:4', s='marble:1', S='marble:2', e='cloth_red:3', b='marble:3'), '''
bb..sWWWWWWs...bb
bbbsWWWWWWWWs.bbb
..bWWWWWWWWWWsb..
..sWWWWWWWWWWs...
..sW###WW###Ws...
..sW#e#WW#e#Ws...
..sW###WW###Ws...
...sWWW##WWWs....
...bSWWWWWWSb....
..bbsW#W#W#sbb...
bbb..W#W#W#..bbb.
bb...ssssss...bb.'''),
    'volcanic': (dict(h='obsidian:3', H='obsidian:4', r='rust:1', R='rust:3', y='fire:5', Y='fire:4', f='fire:3', w='petal_white:4'), '''
..h...........h..
..hH.........Hh..
...hH.......Hh...
R...hHrRRRrHh...R
RR...rRRRRRr...RR
.RRrRRRRRRRRRrRR.
..RrRyyRRRyyRrR..
....R#yYRYy#R....
....rRRRRRRRr....
....rwfwfwfwr....
.....rYwYwYr.....
......rrrrr......'''),
    'crystal': (dict(i='iron:2', I='iron:4', c='crystal_blue:1', C='crystal_blue:2', D='crystal_blue:3', W='crystal_blue:4', v='crystal_violet:3', b='brass:3'), '''
.....iIIIIIi.....
...iIi.....iIi...
..iI..cCDDc..Ii..
.iI..cCDWDCc..Ii.
.I..cCDWWDDCc..I.
.I..CDDWWDDCC..I.
.I..cCCDDCCvc..I.
.iI..cCCDCvc..Ii.
..iI..cCCvc..Ii..
...iIi.cvc.iIi...
.....iIIcIIi.....
.......bbb.......'''),
    'tundra': (dict(b='water:1', B='water:3', L='water:5', w='cloth_white:4', W='cloth_white:2', t='marble:4', y='petal_yellow:4', n='water:4'), '''
...wWwwwwwwwWw...
..wwwwWwwwWwwww..
.bwwBBBBBBBBwwwb.
bbBBBBBBBBBBBBBbb
bLbByyBLnLByyBbLb
.bbBy#BLnLB#yBbb.
..btBBLLnLLBBtb..
..btBBBLLLBBBtb..
..btt#######ttb..
...bt#######tb...
...bBBBBBBBBBb...
....bbbbbbbbb....''')}
def mark(z):
    pal, rows = MARK[z]; rows = [r for r in rows.strip('\n').split('\n')]; w = max(len(r) for r in rows); im = Image.new('RGBA', (w, len(rows)))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch == '#': im.putpixel((x, y), col('ink:0'))
            elif ch != '.': im.putpixel((x, y), col(pal[ch]))
    return im
def ringed(im, c='ink:1'):
    """One dark line round it, so it stands off whatever it hangs on."""
    a = np.array(im); a = np.pad(a, ((1, 1), (1, 1), (0, 0))); s = a[..., 3] > 0; e = np.zeros_like(s)
    for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)): e |= np.roll(np.roll(s, dy, 0), dx, 1)
    a[e & ~s] = col(c); return Image.fromarray(a)
def totem(z):
    """A carved post: the people's mark three times, painted, small feathers at the top."""
    m = ringed(mark(z)); W, H = 25, 66; out = Image.new('RGBA', (W, H)); px = out.load(); cx = 12
    for y in range(H - 5, H - 1):                                         # its shade on the ground
        for x in range(W):
            if ((x - cx - 1) / 8.5) ** 2 + ((y - (H - 4)) / 2.6) ** 2 < 1: px[x, y] = (20, 24, 40, 90)
    ramp = {'forest': 'bark', 'autumn': 'wood', 'coast': 'bark_pale', 'swamp': 'wood_dark', 'fungal': 'bark_pale', 'steppe': 'bark', 'desert': 'sandstone', 'barrens': 'bark_pale', 'volcanic': 'basalt', 'crystal': 'slate', 'tundra': 'bark_dark'}[z]; n = len(RAMPS[ramp])
    for y in range(6, H - 3):
        for x in range(-4, 5): i = [0, 2, 3, 3, 2, 2, 1, 1, 0][x + 4]; i = max(0, i - (1 if y % 9 == 4 and 0 < x + 4 < 8 else 0)); px[cx + x, y] = col('%s:%d' % (ramp, min(n - 1, i + (1 if n > 5 and i else 0)))) if 0 < x + 4 < 8 else col('ink:1')
    for x in range(-3, 4): px[cx + x, 5] = col('%s:%d' % (ramp, n - 1)); px[cx + x, H - 3] = col('ink:1')
    for dx, c in ((-3, 'cloth_red'), (0, 'cloth_yellow'), (3, 'cloth_teal')):
        for y in range(5): px[cx + dx + (dx // 3 if y < 3 else 0), y] = col('%s:%d' % (c, 4 - y // 2))
    s = {'steppe': 1}.get(z, 1); step = (H - 14 - m.height * 3) // 2
    for i in range(3): out.alpha_composite(m, (cx - m.width // 2, 7 + i * (m.height + step + 1)))
    return out
if __name__ == '__main__':
    at = ROOT + 'assets/world/props.png'; pj = ROOT + 'data/props.json'; P = json.load(open(pj)); A = Image.open(at).convert('RGBA'); look = 'look' in sys.argv; shown = []
    FACE = {'forest': 'cloth_teal', 'autumn': 'cloth_orange', 'coast': 'cloth_black', 'swamp': 'magic_green', 'crystal': 'crystal_blue', 'tundra': 'cloth_blue', 'fungal': 'cloth_purple'}
    for z, rmp in FACE.items():
        q = P['hall_' + z]; cell = np.array(A.crop((q['x'], q['y'], q['x'] + q['w'], q['y'] + q['h']))); m = ringed(mark(z)); cx, cy = (57, 73) if z != 'fungal' else (57, 71); done = q.get('clan') == 280
        face = {tuple(int(v) for v in rgb(c)[:3]) for r in (rmp, 'magic_gold', 'ink', 'fur_cream') for c in RAMPS[r]}
        if not done and z != 'fungal':                                     # the old face is painted over in the color of the boards beside it
            for y in range(cy - 9, cy + 9):
                row = [tuple(int(v) for v in cell[y, x]) for x in range(cx - 20, cx + 20)]; free = [c for c in row if c[:3] not in face and c[3] == 255]
                if not free: continue
                b = max(set(free), key=free.count)
                for x in range(cx - 16, cx + 16):
                    if tuple(int(v) for v in cell[y, x, :3]) in face: cell[y, x] = b
        if not done and z == 'fungal':
            pur = {tuple(int(v) for v in rgb(c)[:3]) for r in (rmp, 'ink', 'fur_cream') for c in RAMPS[r]}
            for y in range(67, 76):
                for x in range(43, 72):
                    if tuple(int(v) for v in cell[y, x, :3]) in pur and tuple(int(v) for v in cell[77, 46 if x < 57 else 68, :3]) not in pur: cell[y, x] = cell[77, 46 if x < 57 else 68]
        im = Image.fromarray(cell); im.alpha_composite(m, (cx - m.width // 2, cy - m.height // 2)); shown.append(im)
        if not look: A.paste(im, (q['x'], q['y'])); q['clan'] = 280
    T = {z: totem(z) for z in MARK}; shown += list(T.values())
    if look:
        W = Image.new('RGB', (1500, 900), (110, 150, 100)); x = y = 0; h = 0
        for im in shown:
            t = im.resize((im.width * 3, im.height * 3), 0)
            if x + t.width > 1500: x = 0; y += h + 6; h = 0
            W.paste(t, (x, y), t); x += t.width + 8; h = max(h, t.height)
        W.save('/tmp/c.png'); sys.exit()
    new = [k for k in ('totem_' + z for z in MARK) if k not in P]
    if new: y0 = A.height; B = Image.new('RGBA', (A.width, A.height + 67)); B.paste(A, (0, 0)); A = B; x = 0
    for k in ('totem_' + z for z in MARK):
        t = T[k[6:]]
        if k in new: P[k] = dict(P['totem_goblin'], x=x, y=y0, w=t.width, h=t.height, band=280); x += t.width + 1
        A.paste(t, (P[k]['x'], P[k]['y']))
    P['totem_meadow'] = dict(P['totem_goblin'], band=280)              # the goblins' own, by its zone's name
    A.save(at); json.dump(P, open(pj, 'w')); print('halls %d, totems %d (%d new), atlas %s' % (len(FACE), len(T), len(new), A.size))
