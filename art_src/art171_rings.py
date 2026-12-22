"""1.7.0: the chiefs' dueling rings. Twelve of the village chiefs are bosses with a fight of their own (src/boss_book.gd); each needs open ground:
an oval 21 tiles by 14 with nothing solid in it. This finds the best place for it in the village's map (data/villages/<key>.txt), takes away the
small things that stand there, beats the ground flat, rims it with a path, sets a light at each corner and moves the chief there.
Run it after villages98.py (which draws the maps):   python3 art171_rings.py"""
import os, re, json
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'
KEYS = ['meadow_lookout', 'forest_thornkeep', 'autumn_mill', 'coast_fort', 'swamp_coven', 'fungal_farm', 'steppe_warcamp', 'desert_market', 'barrens_dig', 'volcanic_forge', 'crystal_mine', 'tundra_camp']
P = json.load(open(ROOT + 'data/props.json')); FOLK = set('gsMBE '); src = open(ROOT + 'src/outpost.gd').read()
LEG = dict(re.findall(r'"(.)": "([a-z0-9_{}]+)"', src[src.index('const V_THINGS'):src.index('const V_FOLK')])); RX, RY = 10.4, 7.2
def run(key):
    path = ROOT + 'data/villages/%s.txt' % key; L = open(path).read().split('\n'); z = key.split('_')[0]; gi = L.index('ground'); ti = L.index('things'); leg = dict(LEG)
    for l in L[:gi]:
        if l.startswith('legend '): leg[l[7]] = l[9:]
    G = [list(l[1:-1]) for l in L[gi + 1:ti] if l.startswith('|')]; T = [list(l[1:-1]) for l in L[ti + 1:] if l.startswith('|')]; h, w = len(G), len(G[0]); S = []
    for y in range(h):
        for x in range(w):
            c = T[y][x]
            if c in FOLK: continue
            p = P.get(leg.get(c, '').replace('{z}', z)); pw = (p or {}).get('w', 16) / 16; S.append((x, y, c, pw))
    def cost(cx, cy):
        k = 0
        for x, y, c, pw in S:
            dx = max(0, abs(x - cx) - pw / 2); inside = (dx / RX) ** 2 + ((y - cy) / RY) ** 2 < 1
            up = pw > 3.5 and dx < RX and cy + RY > y - 3 > cy - RY and ((dx / RX) ** 2 + ((y - 2.5 - cy) / RY) ** 2 < 1)
            if inside or up or (c in 'LHST' and (dx / RX) ** 2 + ((y - cy) / RY) ** 2 < 1.3) or (c == 'C' and (dx / RX) ** 2 + ((y - cy) / RY) ** 2 < 1.4): k += 500 if c == 'C' else ((300 if c in 'LHST' else 90) if pw > 3.5 else 4)
        for y in range(int(cy - RY), int(cy + RY) + 1):
            for x in range(int(cx - RX), int(cx + RX) + 1):
                if ((x - cx) / RX) ** 2 + ((y - cy) / RY) ** 2 < 1 and (not (0 <= y < h and 0 <= x < w) or G[y][x] in ' ~#^='): k += 6 if 0 <= y < h and 0 <= x < w and G[y][x] in '.=' else 25
        hall = next(((x, y) for y in range(h) for x in range(w) if T[y][x] == 'B'), (w / 2, h / 2)); return k + .8 * abs(cx - hall[0]) + .8 * abs(cy - hall[1])
    k, cx, cy = min((cost(x, y), x, y) for y in range(8, h - 8) for x in range(12, w - 12)); gone = []
    for x, y, c, pw in S:
        dx = max(0, abs(x - cx) - pw / 2)
        if (dx / RX) ** 2 + ((y - cy) / RY) ** 2 < (1.06 if pw < 3.5 else 1.0) and c != 'C': gone.append(leg.get(c, c)); T[y][x] = ' '
    for y in range(h):
        for x in range(w):
            q = ((x - cx) / RX) ** 2 + ((y - cy) / RY) ** 2
            if T[y][x] == 'B': T[y][x] = ' '
            if q < 1.02 and T[y][x] in 'gsM': T[y][x] = ' '
            if q < 1.22: G[y][x] = 's' if q < .62 and z in ('desert', 'coast') else (',' if q < .8 else ':')
    T[cy][cx] = 'B'
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = cx + sx * 9, cy + sy * 6
            if 0 <= x < w and 0 <= y < h and T[y][x] == ' ': T[y][x] = 'I'
    print(key, (w, h), 'ring at', (cx, cy), 'cost %.0f' % k, 'taken away', gone); L = L[:gi + 1] + ['|' + ''.join(r) + '|' for r in G] + ['things'] + ['|' + ''.join(r) + '|' for r in T] + ['']
    open(path, 'w').write('\n'.join(L))
for k in KEYS: run(k)
