# 0.92.0: the kit's checks on every sprite and tile the pilot redrew, read back from the game's own atlases, next to the same sprites
# before the pilot (from the untouched base copy when it is there). Writes PREVIEW/checks.txt.   python3 art92_checks.py [base project]
import sys
from art92_common import *
BASE = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/ag/base92/tcg-tamer'
props = load_json('data/props.json'); order = load_json('data/ground.json')['order']
PROPS = ['tree_oak0', 'tree_oak1', 'tree_blossom0', 'bush_green', 'bush_berry', 'grass', 'reeds', 'flower_r', 'flower_y', 'flower_w', 'flower_b', 'crop_wheat', 'rock_stone', 'ore_iron']
GROUND = ['meadow', 'forest', 'path', 'sand', 'water', 'water2']
def kind(im): return 'small' if im.width * im.height <= 400 else 'sprite'
def run(root, tag):
    rows = []; pa = Image.open(os.path.join(root, 'assets/world/props.png')).convert('RGBA'); ga = Image.open(os.path.join(root, 'assets/world/ground.png')).convert('RGBA')
    for k in PROPS:
        m = props[k]; im = pa.crop((m['x'], m['y'], m['x'] + m['w'], m['y'] + m['h'])); rows.append(report(im, PAL, kind(im), k))
    for k in GROUND:
        i = order.index(k); rows.append(report(ga.crop((i * 128, 0, i * 128 + 128, 128)), PAL, 'tile', 'ground:' + k))
    fx = Image.open(os.path.join(root, 'assets/creatures/burrow_fox.png')).convert('RGBA')
    for r in range(5):
        for f in range(15): rows.append(report(fx.crop((f * 32, r * 32, f * 32 + 32, r * 32 + 32)), PAL, 'sprite', 'fox_r%d_f%d' % (r, f)))
    if tag == 'after':                                                   # round 2: the marks laid on the ground in drifts (new cells: nothing to compare before)
        da = Image.open(os.path.join(root, 'assets/world/decals.png')).convert('RGBA'); dj = load_json('data/decals.json'); seen = set()
        for key in ('meadow', 'forest', 'ground:path'):
            for rr in dj.get(key, []):
                t = tuple(rr[:4])
                if t in seen: continue
                seen.add(t); rows.append(report(da.crop((t[0], t[1], t[0] + t[2], t[1] + t[3])), PAL, 'decal', 'decal:%s@%d,%d' % (key, t[0], t[1])))
    return rows
out = []
new = run(PROJ, 'after')
out.append('AFTER (0.92 round 2): %d checked, %d pass' % (len(new), sum(r['pass'] for r in new)))
out += [report_line(r) for r in new]
if os.path.exists(BASE):
    old = run(BASE, 'before')
    out.append(''); out.append('BEFORE (base, same cells): %d checked, %d pass' % (len(old), sum(r['pass'] for r in old)))
    out += [report_line(r) for r in old]
open(os.path.join(PREVIEW, 'checks.txt'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out[:1] + [l for l in out if 'FAIL' in l][:20]))
