#!/usr/bin/env python3
"""1.18.0: everything new that stands in the small places (data/scenes) of the steppe, the desert, the barrens, the highlands and the tundra. The pieces are painted in
art280_wb_steppe.py, _desert.py, _barrens.py, _crystal.py and _tundra.py, with the tools of art280_wb_kit.py; this lays them into a band of props.png of their own.
What lies on the ground (large and flat), what moves by itself (@part), and whatever the band has no room for, goes on a sheet of its own, assets/world/wilds.png ("sheet" in data/props.json: DB.prop_tex).
    python3 art280_wilds_b.py look [zone] [names]   draws them on the zone's own ground to /tmp/wilds_b/look_<zone>.png, a person beside them
    python3 art280_wilds_b.py                       installs them (clears its band, lays its pieces, writes their entries; the same result every time)"""
import sys, json, importlib
import numpy as np
from PIL import Image
import art280_wb_kit as K
from art280_wb_kit import P, load_json
BAND = (7870, 8570); ZONES = ('steppe', 'desert', 'barrens', 'crystal', 'tundra'); OF = {}
for z in ZONES:
    n0 = set(K.PIECES); importlib.import_module('art280_wb_' + z)
    for n in K.PIECES:
        if n not in n0: OF[n] = z


def pack(sizes, W, H, spill=None):
    """Where each picture goes: the lowest place it fits, the tallest first, a row and a column between any two. spill: a list for the names of what does not fit."""
    sky = [(0, 0, W)]; at = {}
    for n in sorted(sizes, key=lambda q: (-sizes[q][1], -sizes[q][0], q)):
        w, h = sizes[n][0] + 1, sizes[n][1] + 1; best = None
        for i in range(len(sky)):
            x, y, j, left = sky[i][0], 0, i, w
            if x + w > W + 1: continue
            while left > 0 and j < len(sky): y = max(y, sky[j][1]); left -= sky[j][2]; j += 1
            if left > 1 or y + h > H + 1: continue
            lost = sum((y - sky[k][1]) * sky[k][2] for k in range(i, j))
            if best is None or (y + h, lost, x) < best[0]: best = ((y + h, lost, x), x, y)
        if best is None and spill is not None: spill.append(n); continue
        assert best, ('no room', n, sizes[n])
        _, x, y = best; at[n] = (x, y); new = []
        for a, b, c in sky:                                              # the skyline, raised over the new piece
            if a + c <= x or a >= x + w: new.append((a, b, c)); continue
            if a < x: new.append((a, b, x - a))
            if a + c > x + w: new.append((x + w, b, a + c - x - w))
        new.append((x, y + h, min(w, W - x))); sky = sorted(new)
    return at


def meta(im, m, x, y):
    """The entry of a piece in data/props.json."""
    f = m['foot']; e = {'x': x, 'y': y, 'w': im.width, 'h': im.height, 'solid': 1 if m['solid'] else 0, 'harvest': None, 'hp': 0, 'sway': bool(m['sway']), 'glow': False, 'foot': f, 'wild': m['wild']}
    if f: e['tw'], e['th'] = f
    if m['light']: e['light'] = m['light']; e['glow'] = True
    return e


def look(zones, names):
    import os; os.makedirs('/tmp/wilds_b', exist_ok=True); T = Image.open(P('assets/world/turf.png')).convert('RGB'); at = load_json('data/turf.json')['at']; man = Image.open(P('assets/actors/villager_m07.png')).convert('RGBA').crop((0, 40, 32, 80))
    for z in zones:
        a, b = at[z]; t = T.crop((a * 512, b * 512, a * 512 + 512, b * 512 + 512)); it = [man] + [K.drawn(n)[0] for n in K.PIECES if OF[n] == z and (not names or n in names)]; x = y = rh = 0; pos = []
        for im in it:
            if x + im.width + 6 > 512: x = 0; y += rh + 8; rh = 0
            pos.append((x, y)); x += im.width + 6; rh = max(rh, im.height)
        W = Image.new('RGB', (512, y + rh + 6)); [W.paste(t, (0, k)) for k in range(0, W.height, 512)]; [W.paste(im, q, im) for im, q in zip(it, pos)]; W.resize((W.width * 3, W.height * 3), 0).save('/tmp/wilds_b/look_%s.png' % z); print('/tmp/wilds_b/look_%s.png' % z, len(it) - 1)


def install():
    props = load_json('data/props.json'); atlas = Image.open(P('assets/world/props.png')).convert('RGBA'); mine = [n for n in props if n.startswith('wb_')]
    for n in mine: del props[n]
    used = [n for n, m in props.items() if m['y'] < BAND[1] and m['y'] + m['h'] > BAND[0]]; assert not used, ('the band is taken', used[:4])
    if atlas.height < BAND[1]: big = Image.new('RGBA', (atlas.width, BAND[1]), (0, 0, 0, 0)); big.paste(atlas, (0, 0)); atlas = big
    atlas.paste(Image.new('RGBA', (atlas.width, BAND[1] - BAND[0])), (0, BAND[0])); it = {n: K.drawn(n) for n in K.PIECES}; size = {n: im.size for n, (im, _) in it.items()}; flat = [n for n in it if it[n][1]['wild'].get('lies')]
    at = pack({n: size[n] for n in it if n not in flat}, atlas.width, BAND[1] - BAND[0], flat); strip = {}
    for n in it:                                                         # what moves by itself: its pictures side by side, in as many rows as they need
        for i, q in enumerate(it[n][1]['parts']):
            w, h = q['pics'][0].size; c = min(len(q['pics']), 512 // w); T = Image.new('RGBA', (w * c, h * -(-len(q['pics']) // c)), (0, 0, 0, 0)); [T.paste(im, (k % c * w, k // c * h)) for k, im in enumerate(q['pics'])]; strip[(n, i)] = (T, c)
    own = pack({**{n: size[n] for n in flat}, **{'%s#%d' % k: v[0].size for k, v in strip.items()}}, 512, 4096); H = max(own[n][1] + (size[n] if n in size else strip[(n.split('#')[0], int(n.split('#')[1]))][0].size)[1] for n in own) + 1; S = Image.new('RGBA', (512, H), (0, 0, 0, 0))
    for (n, i), (T, c) in strip.items():
        q = it[n][1]['parts'][i]; x, y = own['%s#%d' % (n, i)]; S.paste(T, (x, y)); it[n][1]['wild'].setdefault('moves', []).append([*q['at'], x, y, *q['pics'][0].size, len(q['pics']), c, q['t']])
    for n in it:
        im, m = it[n]
        if n in own: S.alpha_composite(im, own[n]); props[n] = {**meta(im, m, *own[n]), 'sheet': 'world/wilds'}
        else: x, y = at[n]; atlas.alpha_composite(im, (x, y + BAND[0])); props[n] = meta(im, m, x, y + BAND[0])
    atlas.save(P('assets/world/props.png')); S.save(P('assets/world/wilds.png')); json.dump(props, open(P('data/props.json'), 'w'))
    print(len(it), 'pieces,', len(strip), 'moving parts, rows used', max(at[n][1] + size[n][1] for n in at), 'of', BAND[1] - BAND[0], '| on the sheet of their own', len(own), S.size)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'look': look([z for z in a[1:] if z in ZONES] or ZONES, [n for n in a[1:] if n.startswith('wb_')])
    else: install()
