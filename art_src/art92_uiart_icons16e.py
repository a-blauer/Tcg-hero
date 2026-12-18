# 0.92.0: 16 px icons, part E: materials by tier (bars, ores, hides, leathers, threads, cloth), magic logs and paper by rarity,
# crops and dishes. A tier keeps its shape and changes its material, plus one mark of its own so tiers tell apart at a glance:
# iron is dull with pits, steel has a hard white edge, mithril sparkles, adamant is dark green with a bright green edge.
from art92_uiart_shapes import blank, rows, grid, put, ball, disc, ring, rect, line

I16E = {}

BAR = [
    "..............",
    "..............",
    "..............",
    "..............",
    "...455555554..",
    "..44444444443.",
    ".3333333333322",
    ".3333333333321",
    ".3333333333321",
    ".2222222222211",
    "..............",
    "..............",
    "..............",
    "..............",
]


def _bar(kind):
    g = grid(BAR)
    if kind == 'iron':
        for x in range(4, 11): g[4][x] = '4'
        put(g, '4,7 8,8 10,7', '2'); put(g, '3,4', '4')
    elif kind == 'steel':
        put(g, '4,4 5,4', 'W'); put(g, '2,6', '4')
    elif kind == 'mithril':
        put(g, '4,4', 'W'); put(g, '11,1 11,3 10,2 12,2', 'W'); put(g, '11,2', 'W'); put(g, '2,10 1,11 3,11 2,12', '.')
    elif kind == 'adamant':
        for x in range(4, 11): g[4][x] = 'W'
        put(g, '2,6 3,6', '4')
    return rows(g)


I16E['ingot'] = (_bar('iron'), ['iron'])
I16E['steel'] = (_bar('steel'), ['steel'], {'W': ('petal_white', 4)})
I16E['mithril'] = (_bar('mithril'), ['mithril'], {'W': ('foam', 2)})
I16E['adamant'] = (_bar('adamant'), ['leaf_dark'], {'W': ('magic_green', 3)})

I16E['mithril_ore'] = ([
    "..............",
    "..............",
    ".....3444.....",
    "....34ee43....",
    "...344edd3....",
    "..3444ed4332..",
    "..44444433322.",
    ".3eee44333222.",
    ".33dde4332e22.",
    ".333dd33ed221.",
    "..3333322d21..",
    "..222222221...",
    "...1111111....",
    "..............",
], ['slate', 'mithril'])

I16E['adamant_ore'] = ([
    "..............",
    "......e.......",
    ".....edc......",
    "....3edc3.....",
    "...34edc433...",
    "..3444dc4332..",
    "..44444433e22.",
    ".3444443 edd2.".replace(' ', '3'),
    ".33e443332dd2.",
    ".3edd33322221.",
    "..3dd33322 1..".replace(' ', '2'),
    "..222222221...",
    "...1111111....",
    "..............",
], ['basalt', 'magic_green'])

HIDE = [
    "..............",
    ".44........33.",
    ".4443....3332.",
    "..44444443322.",
    "...444434332..",
    "...444433332..",
    "...443433322..",
    "...443333322..",
    "...443332322..",
    "..44333332222.",
    ".3433....3222.",
    ".33........22.",
    "..............",
    "..............",
]


def _scaled(ramp):
    g = grid(HIDE)
    for y in range(3, 10):
        for x in range(3, 12):
            if g[y][x] != '.' and (x + 2 * (y % 2)) % 4 == 0: g[y][x] = '2' if g[y][x] in '34' else '1'
    return rows(g)


I16E['scalehide'] = (_scaled('leaf_teal'), ['leaf_teal'])
I16E['drakehide'] = (_scaled('leaf_red'), ['leaf_red'])
I16E['frostpelt'] = ([
    "..............",
    ".44........33.",
    ".4544....3432.",
    "..45444443432.",
    "...454444332..",
    "...445443432..",
    "...444443332..",
    "...454434322..",
    "...444443332..",
    "..44343432322.",
    ".4544....3432.",
    ".34........22.",
    "..............",
    "..............",
], ['fur_cream'])

LEATHER = [
    "..............",
    "..............",
    "...44444444...",
    "..4555555543..",
    "..454444444b..",
    "..44444444 3b.".replace(' ', '4'),
    "..43333333333b",
    "..4b3b3b3b3b3b",
    "..43333333332.",
    "..43333333322.",
    "...333333322..",
    "....22222222..",
    "..............",
    "..............",
]


def _leather(ramp, stitch):
    return (LEATHER, [ramp, stitch])


I16E['leather'] = _leather('leather', 'straw')
I16E['scaleleather'] = _leather('leaf_teal', 'straw')
I16E['drakeleather'] = _leather('leaf_red', 'gold')
I16E['frostleather'] = _leather('ice', 'silver')

I16E['silkweed'] = ([
    "..44.....44...",
    ".4544...4543..",
    ".44433..44433.",
    "..3332...3332.",
    "...b2.44.2b...",
    "....b4544b....",
    "....b44433....",
    "....bb3332....",
    ".....bb2b.....",
    "......cb......",
    "......cb......",
    ".....cb.......",
    ".....cb.......",
    "....cc........",
], ['cloth_white', 'reed'])

SPOOL = [
    "...BCCCCCCB...",
    "...BDDDDDDB...",
    "....455543....",
    "....444443....",
    "....433332....",
    "....455543....",
    "....444443....",
    "....433332....",
    "....455543....",
    "....444443....",
    "....333332....",
    "...BCCCCCCB...",
    "...BBBBBBBB...",
    "..............",
]
I16E['sunthread'] = (SPOOL, ['gold', '', 'wood'])
I16E['starthread'] = (SPOOL, ['magic_violet', '', 'wood_dark'])

BOLT = [
    "..............",
    "..............",
    "....44444444..",
    "...4555555544.",
    "..45444444444.",
    "..44333333334c",
    "..43C44444343c",
    "..433333333 3c".replace(' ', '3'),
    "..43C44444343c",
    "..433333333 3c".replace(' ', '3'),
    "..44222222222c",
    "...3222222222.",
    "....11111111..",
    "..............",
]
I16E['cloth'] = (BOLT, ['cloth_white', 'straw', 'cloth_white'])
I16E['silk'] = (BOLT, ['cloth_pink', 'straw', 'petal_white'])
I16E['sunweave'] = (BOLT, ['cloth_yellow', 'cloth_red', 'cloth_orange'])
I16E['starweave'] = (BOLT, ['cloth_navy', 'magic_gold', 'magic_gold'])

# ---- magic logs and paper by rarity
MLOG = None


def _mlog(rar):
    g = blank(14)
    rect(g, 0, 4, 11, 11, '3')
    for y, ch in [(4, '5'), (5, '4'), (6, '4'), (7, '3'), (8, '3'), (9, '2'), (10, '1')]: rect(g, 0, y, 11, y + 1, ch)
    put(g, '2,5 3,5 7,6 8,6 9,6', '3'); put(g, '1,7 2,7 5,8 6,8 7,8 3,9 4,9', '2')
    put(g, '2,6 3,7 4,7 5,6 6,5', 'C'); put(g, '6,9 7,9 8,10', 'B'); put(g, '8,7 9,8', 'D')
    disc(g, 11, 7.5, 2.75, 'B', ry=3.9); disc(g, 11, 7.5, 1.75, 'D', ry=2.9); put(g, '11,7 11,8', 'C'); put(g, '9,4 9,10', '.')
    return (rows(g), ['bark', '', rar])


I16E['mlog1'] = _mlog('rarity_uncommon')
I16E['mlog2'] = _mlog('rarity_rare')
I16E['mlog3'] = _mlog('rarity_epic')
I16E['mlog4'] = _mlog('rarity_mythic')

MPAPER = [
    "...........W..",
    "..CCCCCCCC.W..",
    ".CD44444443WWW",
    ".C4444444443W.",
    ".C4322222443W.",
    ".C4444444443..",
    ".C4322222243..",
    ".C4444444443..",
    ".C4322224443..",
    ".C4444444443..",
    ".C4322222243..",
    ".C3444444443..",
    "..BBBBBBBBBB..",
    "..............",
]
I16E['mpaper1'] = (MPAPER, ['ui_paper', '', 'rarity_uncommon'], {'W': ('rarity_uncommon', 3)})
I16E['mpaper2'] = (MPAPER, ['ui_paper', '', 'rarity_rare'], {'W': ('rarity_rare', 3)})
I16E['mpaper3'] = (MPAPER, ['ui_paper', '', 'rarity_epic'], {'W': ('rarity_epic', 3)})
I16E['mpaper4'] = (MPAPER, ['ui_paper', '', 'rarity_mythic'], {'W': ('rarity_mythic', 3)})

# ---- crops
I16E['wheat'] = ([
    "..4...4...4...",
    ".434.434.434..",
    ".434.434.434..",
    "..343343343...",
    "..434.434.4...",
    "...3433433....",
    "....34343.....",
    ".....b4b......",
    ".....cdc......",
    "....b4b4b.....",
    "...b4.b.4b....",
    "..b4..b..4b...",
    "..b...b...b...",
    "..............",
], ['wheat', 'straw'])


def _mushroom(cap, stem):
    g = blank(14)
    ball(g, 7, 6, 6.4, '1234', ry=4.6)
    rect(g, 0, 7, 14, 14, '.')
    rect(g, 1, 6, 13, 7, '2'); put(g, '1,6 12,6', '.')
    rect(g, 5, 7, 9, 13, 'c'); put(g, '5,7 5,8 5,9 5,10 5,11 5,12', 'd'); put(g, '8,7 8,8 8,9 8,10 8,11 8,12', 'b'); put(g, '5,12 8,12', 'b'); rect(g, 4, 12, 10, 13, 'b')
    put(g, '6,7 7,7', 'a')
    return g


def _mush_rows():
    g = _mushroom('', ''); put(g, '4,3 5,2 9,4', 'W'); return rows(g)


I16E['mushroom'] = (_mush_rows(), ['clay', 'fur_cream'], {'W': ('fur_cream', 3)})


def _glow_rows():
    g = _mushroom('', ''); put(g, '4,3 5,2 9,4 7,2', 'W'); return rows(g)


I16E['glowcap'] = (_glow_rows(), ['magic_teal', 'leaf_teal'], {'W': ('foam', 1)})


def _pumpkin():
    g = blank(14)
    ball(g, 7, 8.4, 6.6, '1234', ry=5.2)
    for x in (4, 7, 10):
        for y in range(4, 14):
            if g[y][x] != '.': g[y][x] = '2' if g[y][x] != '1' else '1'
    put(g, '3,6 4,5 5,5', '5')
    rect(g, 6, 1, 8, 4, 'c'); put(g, '6,1', 'd'); put(g, '8,2 9,2', 'b')
    return rows(g)


I16E['pumpkin'] = (_pumpkin(), ['cloth_orange', 'leaf'], {'5': ('cloth_orange', 4)})


def _coconut():
    g = blank(14)
    ball(g, 7, 7.4, 6.4, '1234', ry=6.2)
    disc(g, 8.4, 8.6, 3.9, 'C', ry=3.6); disc(g, 8.0, 8.2, 2.8, 'E', ry=2.6)
    put(g, '4,4 5,3', '4'); put(g, '3,5', '4')
    return rows(g)


I16E['coconut'] = (_coconut(), ['bark', '', 'cloth_white'])

I16E['lotus'] = ([
    "..............",
    "..............",
    "....444443....",
    "...45555443...",
    "..4552452433..",
    "..45224522432.",
    "..4554455432 .".replace(' ', '2'),
    "..44522422332.",
    "..4445445332..",
    "...44443332...",
    "....333322....",
    "..............",
    "..............",
    "..............",
], ['clay'])

I16E['barley'] = ([
    "...4......4...",
    "..434....434..",
    "..434.4..434..",
    "...3.434..3...",
    "..434434.434..",
    "..434.3..434..",
    "...3.434..3...",
    "....3434.3....",
    ".....343b.....",
    "......cb......",
    "......cb......",
    ".....cb.......",
    ".....c........",
    "..............",
], ['straw', 'reed'])


def _pear():
    g = blank(14)
    ball(g, 7, 7.8, 5.6, '1234', ry=5.8)
    put(g, '4,4 5,3 4,5', '5')
    put(g, '7,1 6,1 8,1 3,3 11,3 2,7 12,7 3,11 11,11', 'W')
    put(g, '7,2 6,2 8,2', '3')
    return rows(g)


I16E['pear'] = (_pear(), ['magic_pink'], {'W': ('straw', 3), '5': ('cloth_pink', 4)})

I16E['chili'] = ([
    "...........bc.",
    "..........bcd.",
    ".........cc...",
    "........4433..",
    ".......445322.",
    "......4453322.",
    ".....4453322..",
    "....445332 2..".replace(' ', '2'),
    "...445332 2...".replace(' ', '2'),
    "..445332 1....".replace(' ', '2'),
    ".44332 21.....".replace(' ', '2'),
    ".43 221.......".replace(' ', '2'),
    ".3221.........",
    "..............",
], ['cloth_red', 'leaf'])


def _yam():
    g = blank(14)
    ball(g, 7, 7.5, 6.6, '1234', ry=4.4)
    put(g, '4,5 5,5 3,6', '4'); put(g, '6,6 9,8 4,9 10,5', '2')
    put(g, '0,8 0,9 13,5 13,6', '.')
    return rows(g)


I16E['yam'] = (_yam(), ['cloth_purple'])

I16E['starfruit'] = ([
    "......44......",
    "......44......",
    ".....4543.....",
    ".....4443.....",
    "44444454433332",
    ".4445444433322",
    "..44444433322.",
    "...444333322..",
    "...443333322..",
    "..44433322222.",
    "..4433322.222.",
    ".4333.....2222",
    ".332.......222",
    "..............",
], ['leaf_gold'])


def _frostb():
    g = blank(14)
    ball(g, 4.6, 9.2, 3.2, '1234'); ball(g, 9.6, 9.6, 3.2, '1234'); ball(g, 7.2, 5.6, 3.2, '1234')
    put(g, '3,8 6,4 8,8', 'W')
    put(g, '6,1 7,1 7,2', 'c'); put(g, '8,0 9,0 9,1 10,1 8,1', 'd')
    return rows(g)


I16E['frostberry'] = (_frostb(), ['ice', 'leaf_teal'], {'W': ('foam', 2)})


# ---- dishes
def _plate(food):
    g = blank(14)
    disc(g, 7, 9.4, 6.9, 'C', ry=3.6); disc(g, 7, 9.0, 5.6, 'E', ry=2.6); disc(g, 7, 9.2, 4.4, 'D', ry=1.8)
    for (x, y, ch) in food: g[y][x] = ch
    return g


def _dish1():
    g = _plate([])
    ball(g, 5.2, 6.6, 3.2, '1234', ry=2.6)
    put(g, '9,6 10,6 9,7 10,7 11,7', 'c'); put(g, '9,5 10,5', 'd'); put(g, '9,8 10,8 11,8', 'b')
    put(g, '7,8 8,8', 'h'); put(g, '8,7', 'i')
    return rows(g)


I16E['dish1'] = (_dish1(), ['wheat', 'leaf', 'ui_paper', 'cloth_orange'])


def _dish2():
    g = blank(14)
    disc(g, 7, 7.6, 6.9, 'C', ry=2.6)
    for y in range(8, 13):
        w = int(6.6 - (y - 8) * 1.1)
        for x in range(7 - w, 7 + w):
            g[y][x] = 'D' if x < 7 else 'C'
    disc(g, 7, 7.6, 5.6, '3', ry=1.8)
    put(g, '4,7 5,7', '4'); put(g, '8,7 9,7', 'c'); put(g, '6,8 10,7', 'b')
    put(g, '5,3 6,2 6,1 8,3 9,2 9,1', 'W')
    return rows(g)


I16E['dish2'] = (_dish2(), ['cloth_orange', 'leaf_teal', 'water_teal'], {'W': ('neutral', 6)})


def _dish3():
    g = _plate([])
    ball(g, 7, 6.6, 4.6, '1234', ry=3.2)
    put(g, '5,5 6,4', '5'); put(g, '10,4 11,3 12,2 12,3', 'h'); put(g, '11,2', 'i')
    put(g, '3,8 4,8 10,8 11,8', 'b')
    return rows(g)


I16E['dish3'] = (_dish3(), ['leather', 'leaf', 'ui_paper', 'fur_cream'], {'5': ('cloth_orange', 3)})


def _dish4():
    g = _plate([])
    ball(g, 7, 6.2, 5.6, '1234', ry=3.6)
    put(g, '4,4 5,3 6,3', '5'); put(g, '5,6 7,5 9,6 8,7 6,7', 'b')
    rect(g, 2, 8, 12, 9, '2')
    put(g, '7,1 7,0', 'W')
    return rows(g)


I16E['dish4'] = (_dish4(), ['wheat', 'berry', 'ui_paper'], {'5': ('wheat', 5), 'W': ('petal_white', 4)})
