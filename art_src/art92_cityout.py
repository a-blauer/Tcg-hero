"""0.92.0 city-out: runs every city-out generator in order on the tree it sits in (houses, shops, works, the Grand Hall, blimp,
notice boards and storefront pieces, street props and the North Gate, the city's paving), and writes the report of every picture
to /tmp/peek_cityout/report.txt. Each generator paints only its own cells and keys, so this is safe to run again on a merged tree.

    cd art_src && python3 art92_cityout.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art92_common import report_line
from art92_cityout_atlas import install, SHEETS
import art92_cityout_houses as H, art92_cityout_shops as S, art92_cityout_works as W, art92_cityout_misc as M
import art92_cityout_props as PR, art92_cityout_ground as G


def main():
    rows = []
    rows += install(H.CELLS, H.build, sheet_name='cityout_houses') or []
    rows += install(S.CELLS, S.build, sheet_name='cityout_shops') or []
    rows += install(W.CELLS, W.works, sheet_name='cityout_works') or []
    rows += M.run() or []
    rows += PR.install() or []
    rows += G.install() or []
    os.makedirs(SHEETS, exist_ok=True)
    out = os.path.join(os.path.dirname(SHEETS), 'report.txt')
    with open(out, 'w') as f:
        for r in rows: f.write(report_line(r) + '\n')
    fails = [r for r in rows if not r['pass']]
    print('%d pictures, %d pass, %d fail; report in %s' % (len(rows), len(rows) - len(fails), len(fails), out))


if __name__ == '__main__':
    main()
