# 0.92.0: 16 px icons, part D: weapons and gear in six grades. One silhouette per kind; the grade is its metal (and a trim):
# 1 leather/plain iron, 2 iron, 3 steel (bright, cool), 4 mithril (pale cyan-silver), 5 adamant (dark green), 6 starglass (violet,
# with points of light). Slots: A blade or plate metal, B grip or strap, C guard or trim, D an accent (gem, shield face).
from art92_uiart_shapes import blank, rows, grid, put, ball, disc, ring, rect, line

TIER = {   # grade -> (metal, grip, trim, accent)
    1: ('iron', 'leather', 'wood', 'cloth_red'),
    2: ('iron', 'leather', 'brass', 'cloth_blue'),
    3: ('steel', 'cloth_navy', 'steel', 'cloth_blue'),
    4: ('mithril', 'cloth_teal', 'silver', 'magic_teal'),
    5: ('leaf_dark', 'cloth_black', 'gold', 'magic_green'),
    6: ('adamant', 'cloth_navy', 'gold', 'magic_violet'),
}
GLINT = {6: ('magic_gold', 4), 5: ('magic_green', 4), 4: ('foam', 2)}
ARMOR = {1: 'leather', 2: 'iron', 3: 'steel', 4: 'mithril', 5: 'leaf_dark', 6: 'adamant'}


def _diag(g, tip_x, tip_y, n, pat):
    """A blade running from its tip down and to the left at 45 degrees: n rows, each row the pattern from left to right."""
    for i in range(n):
        y = tip_y + i; x0 = tip_x - i
        for k, ch in enumerate(pat):
            if ch != ' ' and 0 <= x0 + k < 14 and 0 <= y < 14: g[y][x0 + k] = ch


def sword(t):
    g = blank(14)
    _diag(g, 11, 0, 8, '5443')
    put(g, '11,0', '5'); put(g, '12,0', '4'); put(g, '13,1', '3')
    put(g, '1,6 2,6 2,7 3,7 3,8 4,8 4,9 5,9', 'C'); put(g, '2,6 3,7', 'E'); put(g, '5,9 4,9', 'B')
    put(g, '3,9 2,10 1,11', 'c'); put(g, '2,9 1,10 0,11', 'd'); put(g, '0,12 1,12 0,13 1,13', 'D'); put(g, '0,12', 'E')
    if t >= 4: put(g, '3,8', 'k')
    return rows(g)


def sword_shield(t):
    g = blank(14)
    disc(g, 10.2, 10.2, 3.7, 'k'); ring(g, 10.2, 10.2, 2.6, 3.7, 'D', 'B', split=0.0)
    put(g, '9,9 10,9 9,10', 'l'); put(g, '10,10 11,10 10,11 11,11', 'j'); put(g, '10,10', 'E')
    _diag(g, 11, 0, 7, '5443')
    put(g, '11,0', '5'); put(g, '12,0', '4'); put(g, '13,1', '3')
    put(g, '2,5 3,6 4,7 5,8 6,9', 'C'); put(g, '2,5 3,6', 'E'); put(g, '6,9', 'B')
    put(g, '3,8 2,9 1,10', 'c'); put(g, '2,8 1,9 0,10', 'd'); put(g, '0,11 1,11 0,12 1,12', 'D'); put(g, '0,11', 'E')
    return rows(g)


def greatsword(t):
    g = blank(14)
    _diag(g, 10, 0, 9, '54433')
    put(g, '10,0 11,0', '5'); put(g, '12,0 13,1', '4'); put(g, '13,2', '3'); put(g, '14,0', '.')
    put(g, '0,6 1,6 1,7 2,7 2,8 3,8 3,9 4,9 4,10 5,10 5,11 6,11', 'C'); put(g, '0,6 1,7 2,8', 'E'); put(g, '6,11 5,11', 'B')
    put(g, '2,10 1,11 0,12', 'c'); put(g, '1,10 0,11', 'd'); put(g, '0,13 1,13', 'D')
    if t >= 3: put(g, '3,9', 'k')
    return rows(g)


def daggers(t):
    g = blank(14)
    for i in range(6): put(g, [(11 - i, 1 + i), (12 - i, 1 + i)], '5' if i == 0 else '4')
    for i in range(6): put(g, [(12 - i, 1 + i + 1)], '3')
    put(g, '11,1', '5'); put(g, '12,0', '5')
    put(g, '4,6 5,7 6,8 7,9', 'C'); put(g, '4,6', 'E')
    put(g, '4,8 3,9 2,10', 'c'); put(g, '3,8 2,9', 'd'); put(g, '1,11 2,11', 'D')
    for i in range(6): put(g, [(2 + i, 1 + i), (1 + i, 1 + i)], '4' if i else '5')
    for i in range(5): put(g, [(1 + i, 2 + i)], '3')
    put(g, '1,1', '5'); put(g, '0,0', '5')
    put(g, '9,6 8,7 7,8 6,9', 'C'); put(g, '9,6', 'E')
    put(g, '9,8 10,9 11,10', 'c'); put(g, '10,8 11,9', 'd'); put(g, '12,11 11,11', 'D')
    return rows(g)


CROSSBOW = [
    "......k.......",
    ".....kl.......",
    "....k.d.......",
    "..ACk.d..AC...",
    ".ACCCBdCCCCB..",
    "ACCCddddCCCCB.",
    "BB..ddd.k..BB.",
    ".....d.k......",
    "....edlk......",
    "....edd.......",
    "....ed........",
    "...edd........",
    "...ed.........",
    "...dd.........",
]


def crossbow(t):
    g = grid(CROSSBOW)
    put(g, '6,1 6,2', 'l'); put(g, '6,0', 'k')
    if t >= 4: put(g, '6,5', 'm')
    return rows(g)


# ---- gear
CAP = [
    "..............",
    "..............",
    ".....4444.....",
    "...44544443...",
    "..4454444433..",
    "..4444444333..",
    ".444444433332.",
    ".4444443333 2.".replace(' ', '2'),
    ".CCCCCCCCCCCB.",
    ".CDDDDDDDDDCB.",
    ".BBBBBBBBBBBB.",
    "..............",
    "..............",
    "..............",
]
HELM = [
    "......44......",
    "....445443....",
    "...44544433...",
    "..4454444333..",
    "..4544444333..",
    ".44444444333 2".replace(' ', '2'),
    ".CCCCCCCCCCCB.",
    ".444443433332.",
    ".44443.3.3332.",
    ".4443..3..332.",
    ".4443..3..322.",
    ".3333..3..222.",
    "..222.....22..",
    "..............",
]
VISOR = [
    "......44......",
    "....445443....",
    "...44544433...",
    "..4454444333..",
    "..4544444333..",
    ".44444444333 2".replace(' ', '2'),
    ".443hhhhhh332.",
    ".43hhhhhhhh32.",
    ".444333333332.",
    ".4443333CC332.",
    ".4443333CC322.",
    ".3333333CC222.",
    "..22222222 2..".replace(' ', '2'),
    "..............",
]
CIRCLET = [
    "..............",
    "..............",
    "..............",
    "..............",
    "......kk......",
    ".....kmlk.....",
    ".44..kllj..33.",
    ".54444kj433332",
    ".44444443333 2".replace(' ', '2'),
    "..44.......22.",
    "..............",
    "..............",
    "..............",
    "..............",
]
HORNED = [
    "C............C",
    "CD..........CB",
    ".CD.......CB..",
    ".CD.44444.CB..",
    "..C4544443B...",
    "..44544433 3..".replace(' ', '3'),
    ".44444444333 2".replace(' ', '2'),
    ".CCCCCCCCCCCB.",
    ".444hhhhhh332.",
    ".4443333 3332.".replace(' ', '3'),
    ".4443333.3322.",
    ".3333.3..3222.",
    "..222.....22..",
    "..............",
]
CROWN = [
    "..............",
    "..............",
    "..W....W....W.",
    ".4D...4D...4D.",
    ".44..443..443.",
    ".444.4443.443.",
    ".444444444443.",
    ".4kk44mm44kk3.",
    ".4kj44ml44kj3.",
    ".444444444433.",
    ".CCCCCCCCCCCB.",
    "..BBBBBBBBBB..",
    "..............",
    "..............",
]
JERKIN = [
    "..............",
    "...44....33...",
    "..4454..4433..",
    ".444444443333.",
    ".444CC44CC332.",
    ".4444C44C3332.",
    "..444C44C332..",
    "..444C44C332..",
    "..444C44C332..",
    "..BBBBBBBBBB..",
    "..444CEEC332..",
    "..444C44C332..",
    "..333C33C222..",
    "..............",
]
CUIRASS = [
    "..............",
    ".BB..........B",
    ".B444.....333B",
    ".4454444443332",
    ".44544444433 2".replace(' ', '2'),
    "..454444443 2.".replace(' ', '2'),
    "..44544443332.",
    "..44444443332.",
    "..CCCCCCCCCCB.",
    "..444444433 2.".replace(' ', '2'),
    "..444434333 2.".replace(' ', '2'),
    "...4443433 2..".replace(' ', '2'),
    "....33333 2...".replace(' ', '2'),
    "..............",
]
MAIL = [
    "..............",
    "...44....33...",
    "..4544..4433..",
    ".454545454343.",
    ".545454543432.",
    ".454545434343.",
    "..4545434343..",
    "..5454343432..",
    "..4543434343..",
    "..5434343432..",
    "..CCCCCCCCCB..",
    "..4343434323..",
    "..3232323232..",
    "..............",
]
GLOVE = [
    "....4.4.4.....",
    "...45454543...",
    "...44444443...",
    "...44444443.3.",
    "...444444433 3".replace(' ', '3'),
    "...44444443332",
    "...444444433 2".replace(' ', '2'),
    "...44444443 2.".replace(' ', '2'),
    "...44444433 2.".replace(' ', '2'),
    "...CCCCCCCB...",
    "...CDDDDDDB...",
    "...BBBBBBBB...",
    "..............",
    "..............",
]
GAUNTLET = [
    "....4.4.4.....",
    "...45454543...",
    "...44444443...",
    "...CCCCCCCB...",
    "...444444433..",
    "...444444433 2".replace(' ', '2'),
    "...CCCCCCCB332",
    "...444444433 2".replace(' ', '2'),
    "..4444444433 2".replace(' ', '2'),
    "..CCCCCCCCCB..",
    "..4544444333..",
    "..4444443332..",
    "..3333333222..",
    "..............",
]
BOOT = [
    "..............",
    "...444443.....",
    "...CDDDDB.....",
    "...444443.....",
    "...444433.....",
    "...444333.....",
    "...443332.....",
    "...4433322....",
    "...44333322...",
    "..444333332222",
    "..443333332221",
    "..33333322221.",
    "..bbbbbbbbbbb.",
    "..............",
]
GREAVE = [
    "...4444443....",
    "...4544443....",
    "...CCCCCCB....",
    "...4544333....",
    "...4444332....",
    "...4443332....",
    "...CCCCCCB....",
    "...44433322...",
    "..444433333222",
    "..445443333322",
    "..44443333332 ".replace(' ', '.'),
    "..CCCCCCCCCCB.",
    "..bbbbbbbbbbb.",
    "..............",
]

CHARMS = {
    1: ([
        "......cc......",
        ".....c..c.....",
        "....c....c....",
        "....c....c....",
        ".....c..c.....",
        "......cc......",
        "...44.dd.44...",
        "..45444.4443..",
        "..444343443 3.".replace(' ', '3'),
        "...3434344333.",
        "..44434343 3..".replace(' ', '3'),
        "..4443.343332.",
        "...33..h.333..",
        ".......hh.....",
    ], ['leaf', 'brass', '', 'bark']),
    2: ([
        ".....bbbb.....",
        "....b....b....",
        "....b....b....",
        ".....b..b.....",
        "......bb......",
        "....443333....",
        "...45444333...",
        "..4544..3332..",
        "..444....332..",
        "..444....322..",
        "..3433..3322..",
        "...33333222...",
        "....222222....",
        "..............",
    ], ['iron', 'leather']),
    3: ([
        "..............",
        "..............",
        "....kllllj....",
        "...kmnmmlkj...",
        "...kllllljj...",
        "....454443....",
        "...45443433...",
        "..4544..3433..",
        "..444....332..",
        "..444....322..",
        "..3443..3322..",
        "...33333222...",
        "....222222....",
        "..............",
    ], ['steel', '', '', 'cloth_blue']),
    4: ([
        "..............",
        "....443333....",
        "...45....33...",
        "..45.kkkk.32..",
        "..4.kllllj.2..",
        ".44.klmmlj.32.",
        ".44.kllllj.32.",
        ".43.kjjjjj.22.",
        "..3.......32..",
        "..33.....322..",
        "...3322222....",
        "..........b...",
        "...........b..",
        "............b.",
    ], ['mithril', 'silver', '', 'magic_teal']),
    5: ([
        "......CC......",
        ".....C..C.....",
        "......CC......",
        "...4444443....",
        "..454444433...",
        "..44CCCCC33...",
        ".44CkklkkC32..",
        ".44CklmlkC32..",
        ".44CkkkkjC32..",
        "..43CCCCC22...",
        "..443333322...",
        "...3333222....",
        ".....222......",
        "..............",
    ], ['leaf_dark', '', 'gold', 'magic_green']),
    6: ([
        "......CC......",
        ".....CDDB.....",
        "....CCDDBB....",
        "...CkkkkkjB...",
        "..CklllljjjB..",
        "..CkllWlljjB..",
        "..CklllljjjB..",
        "..CkjjljjjiB..",
        "..CkjjjjjiiB..",
        "...CkjjjiiB...",
        "....CBBBBB....",
        ".....BBBB.....",
        "..............",
        "..............",
    ], ['adamant', '', 'gold', 'cloth_navy']),
}


def gear(slot, t):
    metal = ARMOR[t]; _, grip, trim, acc = TIER[t]
    fx = {'W': GLINT.get(t, ('petal_white', 4))}
    if slot == 'head':
        m = {1: CAP, 2: HELM, 3: VISOR, 4: CIRCLET, 5: HORNED, 6: CROWN}[t]
        ramps = [metal, 'leather' if t == 1 else 'cloth_black', 'leather' if t == 1 else trim, acc if t != 3 else 'ink']
        if t == 1: ramps = ['leather', 'cloth_brown', 'cloth_brown', 'cloth_red']
        return (m, ramps, fx)
    if slot == 'body':
        m = {1: JERKIN, 2: CUIRASS, 3: CUIRASS, 4: MAIL, 5: CUIRASS, 6: CUIRASS}[t]
        ramps = [metal, 'leather' if t <= 2 else grip, trim if t > 1 else 'cloth_brown', acc]
        if t == 1: ramps = ['leather', 'cloth_brown', 'brass', 'cloth_red']
        return (m, ramps, fx)
    if slot == 'hands':
        m = GLOVE if t == 1 else GAUNTLET
        ramps = [metal, 'leather' if t <= 2 else grip, 'cloth_brown' if t == 1 else trim, acc]
        return (m, ramps, fx)
    if slot == 'feet':
        m = BOOT if t == 1 else GREAVE
        ramps = [metal, 'wood_dark', 'cloth_brown' if t == 1 else trim, acc]
        return (m, ramps, fx)
    rws, rp = CHARMS[t]; rp = list(rp) + [''] * (4 - len(rp))
    return (rws, rp, fx)


def weapon(kind, t):
    metal, grip, trim, acc = TIER[t]
    fx = {'W': GLINT.get(t, ('petal_white', 4))}
    if kind == 'sword': return (sword_shield(t), [metal, grip, trim, acc], fx)
    if kind == 'greatsword': return (greatsword(t), [metal, grip, trim, acc], fx)
    if kind == 'dagger': return (daggers(t), [metal, grip, trim, acc], fx)
    stock = 'wood' if t <= 2 else ('wood_dark' if t <= 4 else 'bark_dark')
    return (crossbow(t), [metal, stock, metal if t > 1 else 'iron', 'cloth_white' if t < 6 else 'magic_violet'], fx)


I16D = {}
for _t in range(1, 7):
    for _k in ['sword', 'greatsword', 'dagger', 'crossbow']: I16D['w_%s_%d' % (_k, _t)] = weapon(_k, _t)
    for _s in ['head', 'body', 'hands', 'feet', 'charm']: I16D['g_%s_%d' % (_s, _t)] = gear(_s, _t)
