"""1.20.0: quieter ground for the Glimmer Highlands (its square of assets/world/turf.png). The violet rock keeps its plates, larger, most of their cracks closed;
the mats of silver heath over it have a tuft here and there and no more: they had three thousand short pale strokes, and looked like rain. Takes the place of
art270_highland.py. Emberfall's grounds are art280_land_ground.py's: run that, then this (each writes only its own squares).
    python3 art300_ground.py look      draws it, twice its size, to /tmp/country/highland.png
    python3 art300_ground.py           writes it"""
import json, os, random, sys
import numpy as np
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = 512; G = {'__file__': os.path.join(R, 'art_src/art171_ground.py'), '__name__': 'g171'}
src = open(G['__file__']).read().rstrip(); assert src.endswith('main()'); exec(compile(src[:-len('main()')], 'art171_ground', 'exec'), G)      # its painter's tools, without running it
def hx(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.uint8)
def rock():
    b = 6; t = G['plates'](b, 121, 4, .62, 1, 1)                           # fewer plates, four cracks in ten, and those one step down, not two
    for x, y in G['spots'](5, 40, 123):                                    # a splinter of crystal lying here and there
        for i, w in enumerate((1, 2, 3, 2)):
            for k in range(w): t.put(x + k - w // 2, y + i, b + (3 if k == 0 else 2))
        for k in range(-1, 3): t.put(x + k, y + 4, b - 2)
    c = G['full']('ground_crystal'); return c[np.clip(t.a, 0, len(c) - 1)]
def highland():
    from art270_paving import noise
    B = rock().copy(); r = random.Random(8); heath = [hx(h) for h in ('545d86', '5b658c', '626d93')]; band = np.digitize(noise(6, 5, 2), [.34, .68]); n = noise(5, 77, 2); e = np.zeros(S); i = 0
    while i < S: w = r.choice([1, 2, 2, 3]); e[i:i + w] = r.uniform(0, .035); i += w      # the edge of a mat is a comb of blade tips
    comb = np.stack([np.roll(e, (j // 6) * 37) for j in range(S)]); m = n + comb > .60
    for t in range(3): B[m & (band == t)] = heath[t]
    B[m & ~np.roll(m, -1, 0)] = hx('474d76'); B[m & ~np.roll(m, 1, 0)] = hx('6c779c'); at = []
    for _ in range(4000):                                                 # tufts of three blades, well apart, a shade up or a shade down
        x, y = r.randrange(S), r.randrange(S)
        if not all(m[(y + a) % S, (x + b) % S] for a, b in ((-4, 0), (2, 0), (0, 4), (0, -4))) or any(min(abs(x - a), S - abs(x - a)) ** 2 + (1.5 * min(abs(y - b), S - abs(y - b))) ** 2 < 26 ** 2 for a, b in at): continue
        at.append((x, y)); c = hx('707b9f' if r.random() < .5 else '4c547f')
        for dx, h in ((-2, 2), (0, 4), (2, 3)):
            for d in range(h): B[(y - d) % S, (x + dx + (dx // 2 if d > 1 else 0)) % S] = c
    return B, len(at), float(m.mean())
if __name__ == '__main__':
    B, k, share = highland(); im = Image.fromarray(B, 'RGB'); print(k, 'tufts, heath on', round(share, 2))
    if len(sys.argv) > 1 and sys.argv[1] == 'look': os.makedirs('/tmp/country', exist_ok=True); im.resize((1024, 1024), 0).save('/tmp/country/highland.png')
    else:
        f = os.path.join(R, 'assets/world/turf.png'); T = Image.open(f).convert('RGB'); x, y = json.load(open(os.path.join(R, 'data/turf.json')))['at']['crystal']; T.paste(im, (x * S, y * S)); T.save(f); print('written')
