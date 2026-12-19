"""0.98.0: a quick look at an outpost's village map (data/villages/<key>.txt) before it goes in the game: the ground tile by tile, every
piece standing where the map puts it (drawn from assets/world/props.png the way the game draws a prop), and where its folk live. It also
checks the map: pieces whose footings overlap, a piece standing in water or rock, and names missing from the atlas.

Run from art_src:   python3 village_preview.py <key> [zone]      ->  /tmp/villages/<key>.png
"""
import sys, os, json
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
T = 16
GROUND = {' ': None, 'i': 'ice', 'r': 'ruin', 'k': 'planks', '^': 'lava', '.': 'grass', ',': 'soil', ':': 'path', '=': 'bridge', 'o': 'cobble', '~': 'water', '#': 'rock', 's': 'sand', ';': 'mud'}
GLEG = {'H': 'hut_{z}', 'R': 'hut_round_{z}', 'L': 'hall_{z}', 'S': 'store_{z}', 'T': 'tower_{z}', 'W': 'wall_{z}', 'V': 'wallv_{z}', 'G': 'gate_{z}',
        'N': 'tent_{z}', 'P': 'pen_{z}', 'f': 'fence_{z}', 'F': 'fencev_{z}', 'b': 'barrel', 'c': 'crate', 'k': 'crate_stack', 'h': 'hay_bale',
        'q': 'sacks', 'y': 'loot_pile', 'x': 'cage_beast', 'X': 'cart_cages', 'r': 'rack_{z}', 'D': 'hide_line', 'j': 'jar_soul', 'J': 'soul_bench',
        'O': 'bonfire', 'o': 'campfire', 'p': 'spit_{z}', 'l': 'log_pile', 'K': 'chop_block', 'e': 'bench_log', 'I': 'totem_goblin', 'n': 'banner_{z}',
        'U': 'goblin_flag', 'i': 'skull_pole', 'u': 'lantern_post', 'w': 'well', 'd': 'dummy', 't': 'trap_pile', 'm': 'cabbages', 'A': 'tree_oak0',
        'a': 'tree_oak1', 'z': 'bush_green', 'Z': 'bush_berry', 'v': 'flower_y', '^': 'rock_moss', '&': 'stump', '%': 'fern', '$': 'snare', '!': 'crop_wheat'}
SPAWN = {'g': (220, 60, 60), 's': (255, 150, 40), 'M': (160, 60, 200), 'B': (255, 230, 0), 'C': (255, 255, 255), 'E': (40, 200, 255)}
ZGRASS = {'meadow': (108, 176, 78), 'forest': (70, 120, 60), 'autumn': (170, 130, 70), 'coast': (200, 190, 140), 'swamp': (90, 110, 70), 'fungal': (110, 90, 120),
          'steppe': (160, 160, 90), 'desert': (220, 190, 130), 'barrens': (140, 120, 100), 'volcanic': (70, 60, 60), 'crystal': (120, 130, 150), 'tundra': (225, 235, 240)}
GCOL = {'lava': (230, 90, 30), 'ice': (200, 225, 240), 'ruin': (150, 140, 125), 'planks': (150, 110, 70), 'grass': (108, 176, 78), 'soil': (122, 88, 60), 'path': (176, 150, 104), 'bridge': (150, 104, 64), 'cobble': (140, 136, 128), 'water': (70, 130, 200),
        'rock': (80, 76, 72), 'sand': (220, 200, 140), 'mud': (96, 80, 60)}


def read(key):
    """The map: {name, chief, legend overrides, ground rows, thing rows}."""
    L = {'name': key, 'chief': None, 'legend': {}, 'ground': [], 'things': []}; sect = None
    for raw in open(os.path.join(ROOT, 'data', 'villages', key + '.txt')).read().split('\n'):
        line = raw.rstrip('\n')
        if sect is None or (not line.startswith((' ',)) and line.split(' ')[0] in ('name', 'chief', 'legend', 'ground', 'things', '#')):
            w = line.split(' ', 1)
            if not line or line.startswith('#'): continue
            if w[0] == 'name': L['name'] = w[1]; continue
            if w[0] == 'chief': L['chief'] = w[1]; continue
            if w[0] == 'legend': ch, nm = w[1][0], w[1][2:]; L['legend'][ch] = nm; continue
            if w[0] in ('ground', 'things'): sect = w[0]; continue
        if sect and line.startswith('|'): L[sect].append(line[1:].rstrip('|'))
    return L


def main(key, zone='meadow'):
    props = json.load(open(os.path.join(ROOT, 'data', 'props.json'))); atlas = Image.open(os.path.join(ROOT, 'assets', 'world', 'props.png')).convert('RGBA')
    L = read(key); gr = L['ground']; th = L['things']; H = len(gr); W = max(len(r) for r in gr)
    assert len(th) == H, 'ground has %d rows, things %d' % (H, len(th))
    leg = dict(GLEG); leg.update(L['legend'])
    im = Image.new('RGBA', (W * T, H * T), (60, 110, 50, 255)); d = ImageDraw.Draw(im)
    nat = None; tp = os.path.join(ROOT, 'art_src', 'terrain99', key + '.txt')
    if os.path.exists(tp):
        rows = [r for r in open(tp).read().split('\n') if r and not r.startswith('#')]; ox, oy = len(rows[0]) // 2 - W // 2, len(rows) // 2 - H // 2
        nat = lambda x, y: rows[y + oy][x + ox] if 0 <= y + oy < len(rows) and 0 <= x + ox < len(rows[0]) else '.'
    zg = ZGRASS.get(zone, (108, 176, 78))
    for y, row in enumerate(gr):
        for x, ch in enumerate(row.ljust(W)):
            g = GROUND.get(ch)
            if ch == ' ' and nat: g = {'~': 'water', '#': 'rock', '^': 'lava'}.get(nat(x, y))
            c = (GCOL[g] if g != 'grass' else zg) if g else zg
            k = ((x * 7 + y * 13) % 5) * 3
            d.rectangle((x * T, y * T, x * T + T - 1, y * T + T - 1), fill=(c[0] - k, c[1] - k, c[2] - k, 255))
    taken = {}; probs = []; items = []; spawns = []
    for y, row in enumerate(th):
        for x, ch in enumerate(row):
            if ch in (' ', '.'): continue
            if ch in SPAWN: spawns.append((x, y, ch)); continue
            if ch not in leg: probs.append('unknown %r at %d,%d' % (ch, x, y)); continue
            nm = leg[ch].replace('{z}', zone)
            if nm not in props: probs.append('no art %s at %d,%d' % (nm, x, y)); continue
            m = props[nm]; items.append((y, x, nm))
            g = GROUND.get(gr[y][x] if x < len(gr[y]) else ' ')
            if (g in ('water', 'rock') or (gr[y][x] == ' ' and nat and nat(x, y) in '~#^')) and gr[y][x] != '=' and nm not in ('lm_stilt_hut', 'eel_trap', 'lm_shipwreck', 'rowboat', 'reeds', 'lily', 'pier', 'ship_moored', 'reeds_rush', 'seagrass'): probs.append('%s at %d,%d stands in %s' % (nm, x, y, g))
            cells = [(x, y)]
            if m.get('foot'):
                fw, fh = m['foot']; x0 = x - (fw - 1) // 2; cells = [(xx, yy) for yy in range(y - fh + 1, y + 1) for xx in range(x0, x0 + fw)]
            for c in cells:
                if c in taken: probs.append('%s at %d,%d overlaps %s at %d,%d' % (nm, x, y, taken[c][0], taken[c][1][0], taken[c][1][1]))
                taken[c] = (nm, (x, y))
    for y, x, nm in sorted(items):
        m = props[nm]; spr = atlas.crop((m['x'], m['y'], m['x'] + m['w'], m['y'] + m['h']))
        im.alpha_composite(spr, (x * T + 8 - m['w'] // 2, y * T + 15 - m['h']) if y * T + 15 - m['h'] >= 0 else (x * T + 8 - m['w'] // 2, 0))
    for x, y, ch in spawns:
        d.ellipse((x * T + 3, y * T + 3, x * T + 12, y * T + 12), fill=SPAWN[ch] + (255,), outline=(0, 0, 0, 255))
    os.makedirs('/tmp/villages', exist_ok=True); out = '/tmp/villages/%s.png' % key; im.save(out)
    print(out, '%dx%d' % (W, H), 'pieces', len(items), 'folk', sum(1 for s in spawns if s[2] in 'gsMB'))
    for p in probs: print('  !', p)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'meadow')
