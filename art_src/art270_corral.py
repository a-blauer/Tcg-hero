#!/usr/bin/env python3
"""1.17.0: the corral held an orange ball and a white blob. Now two real animals stand in it, thunder rams from the steppe, one side on and one looking
   out over the rails. Changes the corral's own cell of assets/world/props.png.   python3 art270_corral.py [look]"""
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from art170_kit2 import RAMPS, rgb
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..') + '/'
at = ROOT + 'assets/world/props.png'; m = json.load(open(ROOT + 'data/props.json'))['corral']; sheet = Image.open(at).convert('RGBA'); box = (m['x'], m['y'], m['x'] + m['w'], m['y'] + m['h'])
im = np.array(sheet.crop(box)); wood = {tuple(int(v) for v in rgb(c)[:3]) for r in ('wood', 'wood_dark') for c in RAMPS[r]}
keep = np.array([[im[y, x, 3] > 0 and (im[y, x, 3] < 255 or tuple(int(v) for v in im[y, x, :3]) in wood) for x in range(im.shape[1])] for y in range(im.shape[0])])
print(im.shape, 'colors not of the fence:', len({tuple(p) for p in im[~keep & (im[..., 3] > 0)]}))
pen = im.copy(); pen[~keep] = 0; H = im.shape[0]
ram = Image.open(ROOT + 'assets/creatures/thunder_ram.png').convert('RGBA'); S = ram.height // 5
def cut(f, row): t = ram.crop((f * S, row * S, f * S + S, row * S + S)); return t.crop(t.getbbox())
back = Image.fromarray(np.where((np.arange(H) < 26)[:, None, None], pen, 0).astype(np.uint8)); fore = Image.fromarray(np.where((np.arange(H) >= 26)[:, None, None], pen, 0).astype(np.uint8))
out = back.copy()
def put(t, x, foot):                                                  # a shade under it, then the animal with its feet on that row, inside the rails
    lay = Image.new('RGBA', out.size); sh = np.zeros((H, im.shape[1], 4), np.uint8); Y, X = np.mgrid[:H, :im.shape[1]]; e = ((X - x - t.width / 2) / (t.width * .46)) ** 2 + ((Y - foot + 1) / 3.0) ** 2 < 1; sh[e] = (20, 24, 40, 80)
    out.alpha_composite(Image.fromarray(sh)); lay.paste(t, (x, foot - t.height)); a = np.array(lay); a[:, :3] = 0; a[:, -3:] = 0; out.alpha_composite(Image.fromarray(a))
put(cut(0, 0), 5, 44); q = cut(11, 0); put(q, m['w'] - q.width - 7, 47)
out.alpha_composite(fore)
if 'look' in sys.argv: W = Image.new('RGB', (900, 420), (110, 150, 100)); [W.paste(t.resize((t.width * 6, t.height * 6), 0), (10 + i * 440, 10), t.resize((t.width * 6, t.height * 6), 0)) for i, t in enumerate((Image.fromarray(im), out))]; W.save('/tmp/c.png'); sys.exit()
sheet.paste(out, box[:2]); sheet.save(at); print('corral installed')
