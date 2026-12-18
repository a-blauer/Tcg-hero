# 0.92.0: world1 (region 1, the Greenlands): runs every world1 generator in order and writes world1's keys in the data files. Paints only
# world1's cells (see art92_world1_common.py); safe to run again on a merged tree.  Run from art_src:  python3 art92_world1.py
import importlib
from art92_world1_common import *

MODULES = ['art92_world1_trees', 'art92_world1_plants', 'art92_world1_camp', 'art92_world1_dress', 'art92_world1_landmarks', 'art92_world1_new']
# world1's own keys in data/props.json: the lights its art gives off (the game places them; World._spawn_prop, Lighting.kind_for)
LIGHTS = {'mouth_autumn': 'torch', 'lm_hollow_tree': 'glowshroom'}

def run():
    imgs = {}
    for name in MODULES:
        mod = importlib.import_module(name); imgs.update(mod.install())
    props = load_json('data/props.json')
    for k, kind in LIGHTS.items(): props[k]['light'] = kind
    json.dump(props, open(P('data/props.json'), 'w'))
    gmod = importlib.import_module('art92_world1_ground'); tiles = gmod.install(); dec = gmod.install_decals()
    return imgs, tiles, dec

if __name__ == '__main__':
    imgs, tiles, dec = run()
    rows = report_all(list(imgs.items()), parts={'dgate': None})
    for k, im in tiles.items(): print(report_line(report(im, PAL, 'tile', k)))
    for k, im in dec: print(report_line(report(im, PAL, 'decal', k)))
    print('world1: %d sprites, %d pass; %d grounds; %d marks' % (len(rows), sum(1 for r in rows if r['pass']), len(tiles), len(dec)))
