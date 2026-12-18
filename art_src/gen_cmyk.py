"""What each creature's card takes to print: how much cyan, magenta, yellow and black ink, read off the colours of its own sprite.
A creature that is mostly green wants cyan and yellow; a red one, magenta and yellow; every card wants a little black for its lines.
Writes ../data/cmyk.json: {species: [c, m, y, k]} in units of ink."""
import json
import numpy as np
from PIL import Image
from species import SPECIES

out = {}
for s in SPECIES:
    Z = s['size']; im = np.array(Image.open(f"../assets/creatures/{s['id']}.png").convert('RGBA').crop((0, 0, Z, Z))).astype(float)
    a = im[..., 3] > 128; rgb = im[..., :3][a] / 255.0
    lum = rgb @ np.array([.3, .59, .11]); body = rgb[lum > .16] if (lum > .16).sum() > 20 else rgb         # the outline is black on every card: it is counted once, below
    c, m, y = 1.0 - body[:, 0], 1.0 - body[:, 1], 1.0 - body[:, 2]; k = np.minimum(np.minimum(c, m), y)
    w = np.array([(c - k).mean(), (m - k).mean(), (y - k).mean(), k.mean() * .28 + .04])                    # how much of each, on average, over the creature: colour counts for more than shade
    cov = np.maximum(np.maximum(c, m), y).mean()                                                           # how much of the card is covered at all: a pale creature is a light print
    total = max(2, int(round((3 + min(int(s['tier']), 6)) * (.55 + .6 * cov))))                            # a grander creature is a bigger, denser print
    raw = w / w.sum() * total; n = np.floor(raw).astype(int); rest = total - n.sum()
    for i in np.argsort(-(raw - n))[:rest]: n[i] += 1
    if n[3] < 1:                                                                                           # black for the lines, always
        n[3] = 1; n[int(np.argmax(n[:3]))] -= 1
    out[s['id']] = [int(v) for v in n]
json.dump(out, open('../data/cmyk.json', 'w'), separators=(',', ':'))
names = {s['id']: s['name'] for s in SPECIES}
for i in ('meadow_hopper', 'thistle_boar', 'ember_drake', 'ice_golem', 'sea_serpent', 'crystal_golem', 'bone_colossus', 'elder_morel', 'sand_skink', 'gloom_bat'): print(names[i], out[i])
print(len(out), 'species; total ink by colour:', np.array(list(out.values())).sum(0))
