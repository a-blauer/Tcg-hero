# 1.13.0: what the zone weapons' charged attacks and right-click moves send out, drop and leave behind (HeroShot, HeroPatch), as small pictures.
# Each is a template of letters, lit from the upper left, with the ink outline Fig gives it. Anything that flies is drawn pointing right.
#   python3 art230_shots.py           installs assets/actors/sh_*.png
#   python3 art230_shots.py look      draws them all to /tmp/shots.png
import os, sys
from PIL import Image
from art220_arms import small, P, RAMPS, PAL
for m in ['crystal_blue', 'crystal_violet', 'magic_gold', 'magic_green', 'magic_violet', 'leaf_dark', 'barrens', 'stone', 'sand', 'desert', 'petal_red', 'cloth_black', 'berry', 'lava', 'magic_red', 'bark_pale']:
    try: PAL.ramp(m); RAMPS.setdefault(m, m)
    except Exception: pass
L = {'i': ('iron', 3), 'I': ('iron', 4), 's': ('steel', 3), 'S': ('steel', 5), 'w': ('wood', 3), 'W': ('wood', 4)}
def T(rows, legend, base='wood'): return small(max(len(r) for r in rows) + 2, len(rows) + 2, rows, legend, base)
SHROOM = ['....mmmm....', '..mmMMmmmm..', '.mMMwMmmwmm.', '.mMwwmmmmmd.', 'mmMmmmwwmmdd', 'mmmmmmwwmmdd', 'ddddddddddd.', '...cCCcb....', '....CCcb....', '...cCCccb...']
def big_cap(c, s):
    rows = ['...........mmmmmmmm...........', '.......mmmmMMMMmmmmmmm........', '.....mmMMMMMMMMmmmmwwmmm......', '...mmMMMwwwMMMmmmmmwwwmmmm....', '..mmMMMwwwwwMmmmmmmmwmmmmmm...', '.mmMMMMwwwwwmmmmmmmmmmmmmmdd..', '.mMMMMMMwwwmmmmmwwmmmmmmmmdd..',
            'mmMMMMMmmmmmmmmwwwwmmmmmmmddd.', 'mmMMmmmmmmmmmmmwwwwmmmmwwmddd.', 'mmmmmmmmmmmmmmmmwwmmmmmwwdddd.', 'mmmmmmmmmmmmmmmmmmmmmmmmdddd..', '.dmmmmmmmmmmmmmmmmmmmddddddd..', '..ddddddddddddddddddddddddd...', '....gGgGgcCCCCcccbgGgGgG......', '......gGgcCCCCcccbgGgG........',
            '.........cCCCCcccb............', '.........cCCCccccb............', '.........cCCCccccb............', '........ccCCCcccbbb...........', '........cCCCCccccbb...........', '.......ccCCCcccccbbb..........']
    return T(rows, {'m': (c, 1), 'M': (c, 2), 'd': (c, 0), 'w': ('foam', 2), 'g': (s, 2), 'G': (s, 3), 'c': ('salt', 3), 'C': ('salt', 5), 'b': ('salt', 1)})
OB = ['......a......', '.....aAb.....', '....aAAbb....', '...aAAAbbb...', '..aAAAAbbbb..'] + ['.aSSSSSssdd..', '.aSsgSSsgdd..', '.aSgggSgsdd..', '.aSSgSSsgdd..', '.aSSSSSssdd..', '.aSggSgsgdd..', '.aSgSSggsdd..', '.aSSSSSssdd..', '.aSsggSgsdd..', '.aSgSsSsgdd..'] * 2 + ['aSSSSSSSsddd.', 'aSSSSSSSsddd.', 'dddddddddddd.']
FLY = {
    'harpoon': lambda: T(['...............s...', 'r..............ss..', 'rWWWWWWWWWWWWWsSSs.', 'rwwwwwwwwwwwwwssSSS', 'rWwwwwwwwwwwwwsSSs.', 'r..............ss..', '...............s...'], {**L, 'r': ('straw', 3)}),
    'reed': lambda: T(['f.......h.', 'frrrrrrrhh', 'f.......h.'], {'f': ('leaf', 3), 'r': ('reed', 4), 'h': ('steel', 4)}),
    'ray': lambda: T(['....gggggg...', 'ggggGGGGGGg..', 'gGGGFFFFFFFGg', 'ggggGGGGGGg..', '....gggggg...'], {'g': ('crystal_pink', 2), 'G': ('crystal_pink', 4), 'F': ('foam', 2)}),
    'needle': lambda: T(['mmMMMMW', '.mmMM..'], {'m': ('magic_violet', 1), 'M': ('magic_violet', 3), 'W': ('foam', 2)}),
    'bone': lambda: T(['bB.....bB', 'BWBBBBBWB', 'bBbbbbbBb', 'bb.....bb'], {'b': ('salt', 2), 'B': ('salt', 4), 'W': ('salt', 5)}),
    'skull': lambda: T(['..BBBBb..', '.BWWWBBb.', 'BWWWWWBbb', 'BWvvWBvVb', 'BWvvWBvvb', 'BBBBvvBbb', '.bBBBBBb.', '..BvBvb..', '..bbbbb..'], {'b': ('salt', 2), 'B': ('salt', 4), 'W': ('salt', 5), 'v': ('ink', 0), 'V': ('magic_violet', 3)}),
    'scarab': lambda: T(['.l..l.l..', '..gGGg...', '.gGWGgbbh', 'dddddddBH', '.gGGggbbh', '..gggg...', '.l..l.l..'], {'g': ('magic_gold', 1), 'G': ('magic_gold', 2), 'W': ('magic_gold', 4), 'd': ('magic_gold', 0), 'b': ('cloth_teal', 2), 'B': ('cloth_teal', 4), 'h': ('ink', 1), 'H': ('foam', 2), 'l': ('ink', 0)}),
    'shell': lambda: T(['...pPp...', '.pPWPWPp.', 'pPWPPWPWp', 'pPWPPWPPp', 'dpPPPPPpd', '.dppPppd.', '..ddpdd..', '...dpd...'], {'p': ('crystal_pink', 2), 'P': ('crystal_pink', 4), 'W': ('foam', 2), 'd': ('crystal_pink', 1)}),
    'puffball': lambda: T(['...wwww...', '.wWWWwwww.', '.WWWwwpww.', 'wWWwwwwwwd', 'wWpwwwwpwd', 'wwwwwwwwdd', '.wwpwwwdd.', '..wwwddd..', '....dd....'], {'w': ('salt', 4), 'W': ('salt', 5), 'p': ('magic_violet', 2), 'd': ('salt', 2)}),
    'sunball': lambda: T(['...oooo...', '.ooyyyyoo.', '.oyyWWyyo.', 'oyyWWWWyyo', 'oyWWWWWWyo', 'oyyWWWWyyo', '.oyyWWyyo.', '.ooyyyyoo.', '...oooo...'], {'o': ('fire', 3), 'y': ('magic_gold', 2), 'W': ('magic_gold', 4)}),
    'obelisk': lambda: T(OB, {'a': ('sandstone', 5), 'A': ('gold', 4), 'b': ('gold', 2), 'S': ('sandstone', 4), 's': ('sandstone', 3), 'd': ('sandstone', 1), 'g': ('sandstone', 2)}),
    'meteor': lambda: T(['...rrrRr...', '.rRRllrrrr.', '.RRlllLrrd.', 'rRllLLlrrdd', 'rrrlLlrrldd', 'rrrrlrrllLd', 'drrrrrlLldd', '.drrrrrlrd.', '.ddrrrrddd.', '...dddd....'], {'r': ('basalt', 2), 'R': ('basalt', 4), 'd': ('basalt', 0), 'l': ('lava', 3), 'L': ('lava', 5)}),
    'icicle': lambda: T(['wIIIIid', 'wWIIiid', 'wWIIiid', '.wWIid.', '.wWIid.', '.wWIid.', '.wIIid.', '..wIid.', '..wIi..', '..wIi..', '...Wi..', '...W...', '...w...'], {'w': ('ice', 4), 'W': ('foam', 2), 'I': ('ice', 3), 'i': ('ice', 1), 'd': ('ice', 0)}),
    'shroom_pink': lambda: T(SHROOM, {'m': ('magic_pink', 1), 'M': ('magic_pink', 2), 'd': ('magic_pink', 0), 'w': ('foam', 2), 'c': ('salt', 3), 'C': ('salt', 5), 'b': ('salt', 1)}),
    'shroom_red': lambda: T(SHROOM, {'m': ('petal_red', 2), 'M': ('petal_red', 3), 'd': ('petal_red', 0), 'w': ('foam', 2), 'c': ('salt', 3), 'C': ('salt', 5), 'b': ('salt', 1)}),
    'cap': lambda: big_cap('magic_violet', 'magic_pink'),
    'jaws_open': lambda: T(['w...w.....w...w', 'Ww.wW.....Ww.wW', 'WwwwW.....WwwwW', '.WwwwwwwwwwwwW.', 'bbWwwwwiiwwwwbb', 'bbbbwwwwwwwbbbb', '..bbbbbbbbbbb..'], {'w': ('salt', 4), 'W': ('salt', 5), 'b': ('salt', 2), 'i': ('rust', 2)}),
    'jaws_shut': lambda: T(['.....w.w.w.....', '...wWwWwWwWw...', '..wWwwWwwWwWw..', '..wwWwwWwwWww..', '..bwwwwwwwwwb..', '.bbwwwiiiwwwbb.', '.bbbbwwwwwbbbb.', '..bbbbbbbbbbb..'], {'w': ('salt', 4), 'W': ('salt', 5), 'b': ('salt', 2), 'i': ('rust', 2)}),
    'shoe': lambda: T(['..iiIIIii..', '.iISi.iIIi.', 'iIi.....iIi', 'iSi.....iIi', 'iIi.....iId', 'iIi.....iid', '.iIi...iid.', '..ii...id..'], L | {'d': ('iron', 1), 'S': ('steel', 5)}),
    'prism': lambda: T(['.....w.....', '....wWp....', '....wWp....', '...wWWpp...', '...wWPpp...', '..wWWPppd..', '..wWWPppd..', '.wWWPPpppd.', '.wWWPPpppd.', 'wWWPPPppppd', 'wWWPPPppppd', '.dPPPPpppd.', '..dPPPppd..', '...dPPpd...', '....dpd....', '.....d.....'], {'w': ('foam', 2), 'W': ('crystal_blue', 4), 'P': ('crystal_pink', 3), 'p': ('crystal_pink', 2), 'd': ('crystal_pink', 0)}),
    'flake': lambda: T(['.....w.....', '..w.www.w..', '..ww.w.ww..', '...w.w.w...', '.w..www..w.', 'wwwwwWwwwww', '.w..www..w.', '...w.w.w...', '..ww.w.ww..', '..w.www.w..', '.....w.....'], {'w': ('ice', 4), 'W': ('foam', 2)}),
    'fuse': lambda: T(['.......rrr...', 'f.....rRRrr..', 'fsssssrRrrryh', 'g.....rrrdd..', '.......ddd...'], {'f': ('cloth_white', 4), 'g': ('cloth_white', 2), 's': ('wood_light', 3), 'r': ('petal_red', 2), 'R': ('petal_red', 3), 'd': ('petal_red', 0), 'y': ('straw', 3), 'h': ('fire', 4)}),
    'rock': lambda: T(['.....aa.....', '....aAAs....', '...aAAsss...', '...aAAssd...', '..aAAsssdd..', '..aAAsssdd..', '.aAAAssssdd.', '.aAAssssddd.', 'aAAAsssssddd', 'aAAssssssddd'], {'a': ('stone', 5), 'A': ('stone', 4), 's': ('stone', 3), 'd': ('stone', 1)}),
}
if __name__ == '__main__':
    if 'look' in sys.argv:
        s = Image.new('RGBA', (60 * 7, 60 * 4), (88, 128, 84, 255))
        for i, (n, f) in enumerate(FLY.items()): im = f(); s.alpha_composite(im, (i % 7 * 60 + (60 - im.width) // 2, i // 7 * 60 + (60 - im.height) // 2))
        s.resize((s.width * 3, s.height * 3), Image.NEAREST).save('/tmp/shots.png'); sys.exit()
    for n, f in FLY.items(): f().save(os.path.join(P('assets/actors'), 'sh_%s.png' % n))
    print(len(FLY), 'pictures')
