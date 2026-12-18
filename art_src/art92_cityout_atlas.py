# 0.92.0: how the city-out generators write into the buildings atlas. Each cell keeps its place and size (data/buildings_atlas.json);
# only the cells named are painted (cleared first, so nothing of the old picture is left round the new one). Beside the day picture,
# assets/buildings/buildings_lit.png holds, cell for cell at the same place, what each building looks like lit after dark (only its
# window panes, glowing). The cell's entry in the data gets what the game needs to know about the picture: "door" (the foot of the
# door), "stand" (where someone stands to go in), "smoke" (the top of the chimney, for smoke) and "glass" (the lit panes, [x, y, w, h]
# in the cell). Keys are added or changed one by one; nothing else in the file is touched. New cells (city-out band, y >= 1800) are added
# by add_cell().
import os, json
import numpy as np
from PIL import Image
from art92_common import *

ATLAS = P('assets/buildings/buildings.png')
LIT = P('assets/buildings/buildings_lit.png')
DATA = 'data/buildings_atlas.json'
BAND_Y = 1800                                   # PLAN.md: buildings.png rows from here down are city-out's for new cells
SHEETS = os.environ.get('CITYOUT_SHEETS', '/tmp/peek_cityout/sheets')
BASE = os.environ.get('CITYOUT_BASE', '/home/claude/ag/base93/tcg-tamer')
os.makedirs(SHEETS, exist_ok=True)

def _open():
    atlas = Image.open(ATLAS).convert('RGBA')
    lit = Image.open(LIT).convert('RGBA') if os.path.exists(LIT) else Image.new('RGBA', atlas.size)
    if lit.size != atlas.size:
        big = Image.new('RGBA', atlas.size); big.paste(lit, (0, 0)); lit = big
    return atlas, lit

def _grow(img, h):
    if img.height >= h: return img
    big = Image.new('RGBA', (img.width, h)); big.paste(img, (0, 0)); return big

def add_cell(data, key, w, h, tw, th):
    """A new cell in the city-out band: placed in the first free spot of the band (rows of cells, left to right), unless it is already there."""
    if key in data and int(data[key]['y']) >= BAND_Y and int(data[key]['w']) == w and int(data[key]['h']) == h: return data[key]
    W = 768; y = BAND_Y; x = 0; row_h = 0
    taken = [v for k, v in data.items() if int(v['y']) >= BAND_Y and k != key]
    def free(x, y):
        for v in taken:
            if x < int(v['x']) + int(v['w']) and int(v['x']) < x + w and y < int(v['y']) + int(v['h']) and int(v['y']) < y + h: return False
        return True
    while True:
        if x + w > W: x = 0; y += 4
        if free(x, y): break
        x += 4
    data[key] = {'x': x, 'y': y, 'w': w, 'h': h, 'tw': tw, 'th': th}
    return data[key]

def install(cells, build, sheet_name, only=None, new=None, kind='sprite'):
    """Paint `cells` (names in the atlas data) with build(name, w, h) -> (day, lit, meta). new: {name: (w, h, tw, th)} for cells to add to the band."""
    data = load_json(DATA); atlas, lit_atlas = _open()
    for k, spec in (new or {}).items():
        add_cell(data, k, *spec)
    need_h = max(int(v['y']) + int(v['h']) for v in data.values())
    atlas = _grow(atlas, need_h); lit_atlas = _grow(lit_atlas, need_h)
    base = None
    try: base = Image.open(os.path.join(BASE, 'assets/buildings/buildings.png')).convert('RGBA'); base_data = json.load(open(os.path.join(BASE, DATA)))
    except Exception: base = None
    rows = []; items = []; pairs = []
    for k in cells:
        if only and k not in only: continue
        m = data[k]; w, h = int(m['w']), int(m['h'])
        day, lit, meta = build(k, w, h)
        assert day.size == (w, h), (k, day.size, (w, h))
        atlas.paste(Image.new('RGBA', (w, h)), (int(m['x']), int(m['y']))); atlas.alpha_composite(day, (int(m['x']), int(m['y'])))
        lit_atlas.paste(Image.new('RGBA', (w, h)), (int(m['x']), int(m['y']))); lit_atlas.alpha_composite(lit, (int(m['x']), int(m['y'])))
        for key in ('door', 'stand', 'smoke', 'glass', 'chimneys', 'light', 'lamp'):
            if meta.get(key) is not None: m[key] = meta[key]
            elif key in m and key in ('smoke', 'glass') and meta.get(key) is None and key in meta: del m[key]
        r = report(day, PAL, 'small' if (kind == 'sprite' and w * h <= 400) else kind, k); rows.append(r); print(report_line(r))
        items.append((k, day)); items.append((k + ' lit', _night(day, lit)))
        if base is not None and k in base_data:
            bm = base_data[k]; old = base.crop((int(bm['x']), int(bm['y']), int(bm['x']) + int(bm['w']), int(bm['y']) + int(bm['h'])))
            pairs.append((k + ' before', old)); pairs.append((k + ' after', day))
    atlas.save(ATLAS); lit_atlas.save(LIT)
    save_json(DATA, data)
    if items:
        cols = 8 if max(i.width for _, i in items) < 90 else 4
        sheet(items, os.path.join(SHEETS, sheet_name + '.png'), scale=4, cols=cols, bg=PAL.col('grass_meadow', 4))
        if pairs: sheet(pairs, os.path.join(SHEETS, sheet_name + '_before_after.png'), scale=4, cols=cols, bg=PAL.col('grass_meadow', 4))
    return rows

def _night(day, lit):
    """For the sheets: the building as it looks after dark: darkened and blued (as the light map does), its lit panes at full colour."""
    a = np.array(day).astype(float); a[..., :3] *= np.array([0.32, 0.33, 0.48]); im = Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
    im.alpha_composite(lit); return im
