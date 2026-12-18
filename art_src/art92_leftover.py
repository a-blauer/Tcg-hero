# 0.92.0 (task leftover): runs every leftover generator in order, prints the kit's report() for each sprite, and writes the before | after
# sheets (4x, on the grounds they stand on) to PREVIEW (/tmp/peek_leftover/sheets).   python3 art92_leftover.py [--no-sheets]
# Paints only: the twelve props.json cells listed in art92_leftover_props.PIECES, assets/world/exit_ladder.png, exit_shaft.png.
import os, sys
from art92_leftover_common import *
import art92_leftover_props as LP
import art92_leftover_exit as LE

BASE92 = os.environ.get('BASE92', '/home/claude/ag/base92/tcg-tamer')

def main():
    props = LP.install(); ex = LE.install()
    print('-- props.png cells'); rows = report_all(props)
    print('-- exit'); rows += report_all(ex[:1]); rows += report_all(ex[1:], kinds={'exit_shaft': 'fx'})
    print('report(): %d of %d pass' % (sum(1 for r in rows if r['pass']), len(rows)))
    if '--no-sheets' in sys.argv or not os.path.isdir(BASE92): return
    old = Image.open(os.path.join(BASE92, 'assets/world/props.png')).convert('RGBA'); pj = load_json('data/props.json')
    pairs = []
    for k, im in props:
        m = pj[k]; pairs.append((k + ' before', old.crop((m['x'], m['y'], m['x'] + m['w'], m['y'] + m['h'])))); pairs.append((k + ' after', im))
    for k, im in ex[:1]:
        pairs.append((k + ' before', Image.open(os.path.join(BASE92, 'assets/world/%s.png' % k)).convert('RGBA'))); pairs.append((k + ' after', im))
    for bg, col in (('grass', PAL.col('grass_meadow', 4)), ('sand', PAL.col('sand', 4)), ('snow', PAL.col('snow', 5)), ('cave', PAL.col('slate', 2))):
        sheet(pairs, os.path.join(PREVIEW, 'leftover_%s_4x.png' % bg), scale=4, cols=6, bg=col)
        sheet([(k, im) for k, im in props] + ex[:1], os.path.join(PREVIEW, 'leftover_%s_1x.png' % bg), scale=1, cols=13, bg=col)
    print('sheets in', PREVIEW)

if __name__ == '__main__':
    main()
