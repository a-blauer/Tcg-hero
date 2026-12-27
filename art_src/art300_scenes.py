"""1.20.0: the small places made by hand (data/scenes/<zone>.json) had the old single tufts and flowers about them too: four or five each. Two in five of each sort
stay, as the clumps of art300_clumps.py, where there is room for one. Bones and shells stay as they are. Has been run; running it again finds nothing to do."""
import glob, json, math, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); P = json.load(open(os.path.join(R, 'data/props.json')))
from art300_clumps import ANY, OWN
n0 = n1 = 0
for f in sorted(glob.glob(os.path.join(R, 'data/scenes/*.json'))):
    b = os.path.basename(f)[:-5]; D = json.load(open(f)); was = open(f).read(); M = {**ANY, **OWN.get(b, {})}
    for s in D:
        small = [p for p in s.get('props', []) if str(p[2]).rstrip('!') in M]
        if not small: continue
        rest = [p for p in s['props'] if p not in small]; out = []; sorts = {}; n0 += len(small)
        for p in small: sorts.setdefault(str(p[2]).rstrip('!'), []).append(p)
        block = [(q[0], q[1], P.get(str(q[2]).rstrip('!'), {}).get('w', 16) / 32. + .4) for q in rest] + [(g['at'][0], g['at'][1], 1.2) for g in s.get('folk', []) + s.get('read', []) + ([s['find']] if s.get('find') else [])]
        for k, L in sorts.items():
            want = max(1, int(round(len(L) * .4))); got = 0
            L.sort(key=lambda p: min([math.hypot((p[0] - o[0]) / 1.4, p[1] - o[1]) for o in block if o[2] > .9] or [0]) + (0 if got else 0))      # the ones against something first
            for p in L:
                if got >= want: break
                if any(abs(p[0] - x) < w + 1.0 and -1.4 < p[1] - y < 1.0 for x, y, w in block) or any(abs(p[0] - q[0]) < 2.2 and abs(p[1] - q[1]) < 1 for q in out): continue
                out.append([p[0], p[1], 'clump_' + M[k]]); got += 1
        n1 += len(out); s['props'] = rest + out
    new = was; at = 0
    for s in D:                                                            # only the lists of props are written anew: the files are laid out by hand
        if 'props' not in s: continue
        at = new.index('"id": "%s"' % s['id'], 0); i = new.index('"props": ', at) + 9; d = 0
        for j in range(i, len(new)):
            d += (new[j] == '[') - (new[j] == ']')
            if d == 0: break
        if json.loads(new[i:j + 1]) != s['props']: new = new[:i] + json.dumps(s['props'], ensure_ascii=False) + new[j + 1:]
    json.loads(new)
    if new != was: open(f, 'w').write(new)
print(n0, 'single plants ->', n1, 'clumps')
