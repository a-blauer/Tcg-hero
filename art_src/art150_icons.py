# 1.5.0: icons for the three contraptions that get you over the barriers between regions (the Rope Bridge, the Climbing Rig and the
# Cooling Charge), drawn in the kit of art92_uiart_icons and set into free cells of assets/ui/icons.png (row 17, after the dishes).
# Re-runnable: it paints only its own three cells and adds only its own keys to data/icons.json.
#   python3 art_src/art150_icons.py
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from art92_uiart_common import *

# digits: the first ramp, dark (1) to light (5); a-e the second ramp; A-E the third.
ICONS = {
    'rope_bridge': ([      # a short run of plank bridge, seen from above at a slant, with its two rope rails
        "..............",
        "..........d...",
        ".........dcd..",
        "........d44d..",
        ".......d4432d.",
        "......d4432d..",
        ".....d4432d...",
        "....d4432d....",
        "...d4432d.....",
        "..d4432d......",
        ".d4432d.......",
        "..d32d........",
        "...dd.........",
        "..............",
    ], ['wood', 'straw']),
    'climbing_rig': ([      # an iron hook at the top, a rope ladder hanging from it
        "......AAA.....",
        ".....A...B....",
        ".....B...C....",
        "......CC......",
        "....c....c....",
        "....c4444c....",
        "....c....c....",
        "....c4444c....",
        "....c....c....",
        "....c4444c....",
        "....c....c....",
        "....c3333c....",
        "....b....b....",
        "..............",
    ], ['wood', 'straw', 'iron']),
    'cooling_charge': ([      # a round salt bomb, bound with cord, its fuse lit
        "..........E...",
        ".........D....",
        "........c.....",
        "......cc......",
        "....455554....",
        "...45555554...",
        "..4555555554..",
        "..ab55555ba4..",
        "..4555555543..",
        "..4455555433..",
        "...44444433...",
        "....443333....",
        "..............",
        "..............",
    ], ['salt', 'straw', 'fire']),
}
CELLS = {'rope_bridge': [48, 272], 'climbing_rig': [64, 272], 'cooling_charge': [80, 272]}


def main():
    ip = P('data/icons.json'); icons = json.load(open(ip))
    atlas = Image.open(P('assets/ui/icons.png')).convert('RGBA')
    for k, (x, y) in CELLS.items():
        for o, (ox, oy) in icons.items():
            if o != k and [ox, oy] == [x, y]: raise SystemExit('cell %d,%d is taken by %s' % (x, y, o))
        im = icon(ICONS[k][0], ICONS[k][1])
        atlas.paste((0, 0, 0, 0), (x, y, x + 16, y + 16)); atlas.alpha_composite(im, (x, y)); icons[k] = [x, y]
        print(report_line(check(k, im, 'small', 3)))
    atlas.save(P('assets/ui/icons.png'))
    open(ip, 'w').write(json.dumps(icons, separators=(', ', ': ')))
    # the 24 px set (art92_uiart_icons24): the same drawings made half again as large, in cells after the last one used
    from art92_uiart_icons24 import up
    jp = P('data/icons24.json'); d24 = json.load(open(jp)); a24 = Image.open(P('assets/ui/icons24.png')).convert('RGBA')
    used = {tuple(v) for k, v in d24.items() if k not in ICONS}; cols = a24.width // 24
    free = [(x, y) for y in range(0, a24.height + 48, 24) for x in range(0, cols * 24, 24) if (x, y) not in used]
    for k in ICONS:
        x, y = tuple(d24[k]) if k in d24 else free.pop(0)
        if y + 24 > a24.height: big = Image.new('RGBA', (a24.width, y + 24), (0, 0, 0, 0)); big.alpha_composite(a24, (0, 0)); a24 = big
        im = icon(up(ICONS[k][0]), ICONS[k][1], size=24)
        a24.paste((0, 0, 0, 0), (x, y, x + 24, y + 24)); a24.alpha_composite(im, (x, y)); d24[k] = [x, y]
        print(report_line(check(k + '@24', im, 'small', 3)))
    a24.save(P('assets/ui/icons24.png')); open(jp, 'w').write(json.dumps(d24, separators=(', ', ': ')))
    os.makedirs(OUT_SHEETS, exist_ok=True)
    names_sheet([(k, icon(ICONS[k][0], ICONS[k][1])) for k in ICONS], os.path.join(OUT_SHEETS, 'icons150.png'), scale=6, cols=3)
    print('icons150: drawn', ', '.join(ICONS))


if __name__ == '__main__':
    main()
