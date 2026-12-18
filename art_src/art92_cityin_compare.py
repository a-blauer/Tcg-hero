"""0.92.0 (cityin): before | after sheets of this task's art, at 4x on the shop's boards: fixtures (every model, from the front), their
turns, decorations, the city's furniture and rugs, the room pieces' predecessors and the shops' back walls. Reads the untouched copy's
atlases (BASE) and this copy's. Run from art_src:  python3 art92_cityin_compare.py BASE_COPY OUT_DIR
"""
import sys, os, json
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); NEW = os.path.dirname(HERE)
BASE = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/ag/base93/tcg-tamer'
OUT = sys.argv[2] if len(sys.argv) > 2 else '/tmp/cityin/cmp'
os.makedirs(OUT, exist_ok=True)
FLOOR = (124, 84, 56, 255)


def crop(root, atlas, meta, key):
    m = meta[key]; im = Image.open(os.path.join(root, atlas)).convert('RGBA')
    if isinstance(m, list): x, y, w, h = m[:4]
    else: x, y, w, h = m['x'], m['y'], m['w'], m['h']
    return im.crop((x, y, x + w, y + h))


def pairs_sheet(pairs, path, sc=4, cols=4, title=''):
    """[(label, before, after)] -> a sheet: each pair side by side on the boards' colour, labelled."""
    cw = max(b.width + a.width for _, b, a in pairs) * sc + 3 * 8; ch = max(max(b.height, a.height) for _, b, a in pairs) * sc + 24
    rows = (len(pairs) + cols - 1) // cols
    out = Image.new('RGBA', (cw * cols, ch * rows + 20), (40, 36, 46, 255)); d = ImageDraw.Draw(out)
    d.text((6, 4), title + '   (each pair: before | after, 4x)', fill=(255, 255, 255))
    for i, (lab, b, a) in enumerate(pairs):
        x0 = (i % cols) * cw; y0 = (i // cols) * ch + 20
        cell = Image.new('RGBA', (cw - 4, ch - 4), FLOOR); out.alpha_composite(cell, (x0 + 2, y0 + 2))
        bb = b.resize((b.width * sc, b.height * sc), Image.NEAREST); aa = a.resize((a.width * sc, a.height * sc), Image.NEAREST)
        out.alpha_composite(bb, (x0 + 6, y0 + ch - 20 - bb.height)); out.alpha_composite(aa, (x0 + 14 + bb.width, y0 + ch - 20 - aa.height))
        d.text((x0 + 6, y0 + ch - 16), lab, fill=(255, 255, 255))
    out.save(path); print(path, out.size)


def main():
    bf = json.load(open(os.path.join(BASE, 'data/fixtures_atlas.json'))); nf = json.load(open(os.path.join(NEW, 'data/fixtures_atlas.json')))
    models = sorted({k[:-2] for k in nf if k[-2] == '_' and k[-1] in '0123' and '_f' not in k})
    for part in range(0, len(models), 36):
        pairs = [(m, crop(BASE, 'assets/buildings/fixtures.png', bf, m + '_0'), crop(NEW, 'assets/buildings/fixtures.png', nf, m + '_0')) for m in models[part:part + 36]]
        pairs_sheet(pairs, os.path.join(OUT, 'cmp_fixtures_%d.png' % (part // 36)), title='Fixtures and stations, front views %d-%d' % (part + 1, part + len(pairs)))
    turns = [('%s %d' % (m, k), crop(BASE, 'assets/buildings/fixtures.png', bf, '%s_%d' % (m, k)), crop(NEW, 'assets/buildings/fixtures.png', nf, '%s_%d' % (m, k)))
             for m in ('card_press@3', 'smelter', 'town_hall', 'kitchen') for k in range(4)]
    pairs_sheet(turns, os.path.join(OUT, 'cmp_fixture_turns.png'), title='Four turns')
    frames = [('%s f%d' % (m, f), crop(BASE, 'assets/buildings/fixtures.png', bf, '%s_0%s' % (m, '_f%d' % f if f else '')), crop(NEW, 'assets/buildings/fixtures.png', nf, '%s_0%s' % (m, '_f%d' % f if f else '')))
              for m in ('smelter', 'tannery') for f in range(8)]
    pairs_sheet(frames, os.path.join(OUT, 'cmp_fixture_frames.png'), title='Working frames')
    st = [(m, crop(BASE, 'assets/buildings/fixtures.png', bf, m + '_0'), crop(NEW, 'assets/buildings/fixtures.png', nf, m + '_0'))      # 0.92.0: the stations whose models are other machines
          for s_ in ('alchemist', 'kitchen', 'pack_sealer') for m in (s_, s_ + '@2', s_ + '@3')]
    st += [('%s f%d' % (m, f), crop(BASE, 'assets/buildings/fixtures.png', bf, '%s_0_f%d' % (m, f)), crop(NEW, 'assets/buildings/fixtures.png', nf, '%s_0_f%d' % (m, f)))
           for m, fs in (('kitchen', (2, 4)), ('pack_sealer@2', (2, 5)), ('alchemist@3', (3, 6))) for f in fs]
    pairs_sheet(st, os.path.join(OUT, 'cmp_station_models.png'), cols=3, title='Stations by model: 1 | 2 | 3 (alchemist, kitchen, pack sealer), then working frames')
    bd = json.load(open(os.path.join(BASE, 'data/decor_atlas.json'))); nd = json.load(open(os.path.join(NEW, 'data/decor_atlas.json')))
    pieces = sorted({k[:-2] for k in nd})
    for part in range(0, len(pieces), 44):
        pairs = [(p, crop(BASE, 'assets/buildings/decor.png', bd, p + '_0'), crop(NEW, 'assets/buildings/decor.png', nd, p + '_0')) for p in pieces[part:part + 44]]
        pairs_sheet(pairs, os.path.join(OUT, 'cmp_decor_%d.png' % (part // 44)), cols=6, title='Decorations %d-%d' % (part + 1, part + len(pairs)))
    bp = json.load(open(os.path.join(BASE, 'data/props.json'))); np_ = json.load(open(os.path.join(NEW, 'data/props.json')))
    keys = sorted(k for k in np_ if k.startswith('in_') or k.startswith('rug_'))
    pairs = [(k, crop(BASE, 'assets/world/props.png', bp, k), crop(NEW, 'assets/world/props.png', np_, k)) for k in keys]
    pairs_sheet(pairs, os.path.join(OUT, 'cmp_furniture.png'), cols=6, title="The city shops' furniture and rugs")
    bw = json.load(open(os.path.join(BASE, 'data/walls.json'))); nw = json.load(open(os.path.join(NEW, 'data/walls.json')))
    walls = [(k, crop(BASE, 'assets/interior/walls.png', bw, k), crop(NEW, 'assets/interior/walls.png', nw, k)) for k in sorted(nw)]
    for part in range(0, len(walls), 6):
        out = Image.new('RGBA', (392 * 2 * 2 + 30, 6 * (72 * 2 + 20)), (40, 36, 46, 255)); d = ImageDraw.Draw(out)
        for i, (k, b, a) in enumerate(walls[part:part + 6]):
            y = i * (72 * 2 + 20); d.text((4, y + 2), k + '  (before | after, 2x)', fill=(255, 255, 255))
            out.alpha_composite(b.resize((b.width * 2, b.height * 2), Image.NEAREST), (4, y + 16)); out.alpha_composite(a.resize((a.width * 2, a.height * 2), Image.NEAREST), (392 * 2 + 20, y + 16))
        out.save(os.path.join(OUT, 'cmp_walls_%d.png' % (part // 6)))
    g = json.load(open(os.path.join(NEW, 'data/ground.json')))['order']
    tiles = []
    for k in ('planks', 'workfloor', 'rug', 'wall_dark'):
        i = g.index(k); tiles.append((k, Image.open(os.path.join(BASE, 'assets/world/ground.png')).convert('RGBA').crop((i * 128, 0, i * 128 + 128, 128)), Image.open(os.path.join(NEW, 'assets/world/ground.png')).convert('RGBA').crop((i * 128, 0, i * 128 + 128, 128))))
    pairs_sheet(tiles, os.path.join(OUT, 'cmp_floors.png'), sc=2, cols=2, title='Floors (2x)')


if __name__ == '__main__':
    main()
