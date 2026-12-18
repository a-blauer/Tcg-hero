# 0.92.6: builds and installs the PixelLab card pictures.
#   python3 pl95_build.py [ids|all] [--install] [--sheet=name]
#   Creature art: pl95/c<idx>.png (Common, the picked variant), pl95/f<idx>_<form>.png (Rare/Epic/Mythic edits, when made);
#   the Uncommon, and any form not made yet, is recoloured in code from the Common. Backgrounds: pl95_bg.
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import pl95_tools as T, pl95_bg as BG, pl95_cards as PC
from pl95_picks import PICKS
import art93_forms as FORMS
from art93_scenes import mood_of
from art93_kit import ROW_Y, ROW_SIZE, WIN, P
import art93_run as RUN

CRE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pl95', 'cre.json')))
IDS = [c['id'] for c in CRE]
FLY = {c['id']: c.get('flying', False) or c.get('plan') in ('floater',) for c in CRE}
AIR = {'meadow_hopper', 'dew_slime', 'bramble_hen', 'moss_wolf', 'capling', 'hollow_owl', 'fern_raptor', 'snow_hare', 'frost_lynx',
       'bog_toad', 'cinder_imp', 'prism_moth', 'star_stag', 'salt_gull', 'harbor_pelican', 'ember_owl', 'thorn_fox', 'puff_moth',
       'rot_toad', 'storm_hawk', 'carrion_bird', 'mesa_ram', 'gargoyle', 'surf_otter'}     # caught in the air by their pose: no ground shadow
for _s in AIR: FLY[_s] = True
SB = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pl95', 'scene_biome.json')))


# sides where a creature's picture ends in a straight cut, as generated (before any mirroring); 'B' is also found by itself
CUTS = {'bramble_hen': 'LB', 'soot_bat': 'L', 'prism_moth': 'LT', 'snow_hare': 'L', 'snowcap_penguin': 'L', 'boss_fungal': 'R',
        'boss_crystal': 'TR', 'boss_wyrm': 'RB', 'candle_wisp': 'RB', 'boss_lich_owl': 'R'}
OVR = {(25, 3): 'pl95/f2_25_3.png', (16, 4): 'pl95/f2_16_4.png'}       # redone form edits


def src(p):
    return T.trim(T.despeckle(Image.open(p).convert('RGBA')))


def cuts_of(idx, sid, im):
    c = set(CUTS.get(sid, ''))
    if T.cut_sides(im)[1]['B'] >= 30: c.add('B')
    if PICKS.get(idx, (0, False))[1]: c = {{'L': 'R', 'R': 'L'}.get(k, k) for k in c}
    return c


def art(idx, sid, form):
    cp = 'pl95/c2_%d.png' % idx
    base = src(cp if os.path.exists(cp) else 'pl95/c%d.png' % idx)
    mir = PICKS.get(idx, (0, False))[1]
    fp = OVR.get((idx, form)) or ('pl95/f2x_%d_%d.png' % (idx, form) if os.path.exists(cp) else 'pl95/f%d_%d.png' % (idx, form))
    if form >= 2 and os.path.exists(fp):
        im = src(fp)
    else:
        im = T.recolour_soft(base, sid, form) if form else base
    im = T.snap(im)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if mir else im


def build(sid):
    idx = IDS.index(sid); forms = FORMS.forms_of(sid); b = SB[sid]
    bgs, crs = [], []
    for fi, f in enumerate(forms):
        mood, kind = mood_of(f)
        bgs.append(BG.background(b, mood)); crs.append(art(idx, sid, fi))
    cp = 'pl95/c2_%d.png' % idx
    raw = src(cp if os.path.exists(cp) else 'pl95/c%d.png' % idx)
    return PC.card_rows(bgs, crs, flying=FLY.get(sid, False), cuts=cuts_of(idx, sid, raw))


def main(args):
    install = '--install' in args
    name = next((a.split('=')[1] for a in args if a.startswith('--sheet=')), 'pl95')
    ids = [a for a in args if not a.startswith('--')]
    if not ids or ids == ['all']: ids = [IDS[i] for i in sorted(PICKS)]
    tiles = []
    for sid in ids:
        sh, focus, tall = build(sid)
        if install:
            bad = RUN.check(sh)
            if bad: print(sid, 'FAIL', bad); continue
            sh.save(P('assets/card_art/%s.png' % sid))
            d = json.load(open(P('data/card_art.json'))); d[sid] = {'focus': focus, 'credit': 'PixelLab'}
            open(P('data/card_art.json'), 'w').write(json.dumps(d, indent=1) + '\n')
        tiles.append((sid, [sh.crop((0, ROW_Y[r], ROW_SIZE[r][0], ROW_Y[r] + ROW_SIZE[r][1])) for r in range(4)] + [tall[4].crop(WIN[3])]))
    if not tiles: return
    cw = sum(t.width + 4 for t in tiles[0][1]) + 6; rh = 104 + 12
    out = Image.new('RGBA', (cw, rh * len(tiles)), (30, 30, 34, 255)); d = ImageDraw.Draw(out)
    for i, (sid, ts) in enumerate(tiles):
        y0 = i * rh; d.text((2, y0), sid, fill=(255, 255, 120)); x = 0
        for t in ts: out.alpha_composite(t, (x, y0 + 11)); x += t.width + 4
    os.makedirs('/tmp/cardfix', exist_ok=True); out.save('/tmp/cardfix/%s.png' % name); print('sheet', '/tmp/cardfix/%s.png' % name, len(tiles))


if __name__ == '__main__':
    main(sys.argv[1:])
