h, hh, f, x, d, sp, lk = 'salem', 'homeh', 'fightp', 'shop', 'digh', 'titlep', 'looksp'
P = take('playh'); Pc = take('playc'); X = take(x); Hw = take(hh); Ff = take(f); Tt = take('tablen'); Dd = take(d); Hk = take(h); Dk = take('digk'); Bd = take('buildm')
EXTRA = []
BENCH = (36, 90, 1.5); LOW = 1018                                 # the bench alone, with the line that says what to do over it; and the words below the work, never over the hand
# ---------------------------------------------------------------- 0-5: the cards are made by hand, one mini game after another: the pointer does it all
shot('ink', 'playh', P.when('ink', 'ink step 1') - 58, 60, crop=BENCH, snd=-15.5, up=18, tail=.7)              # taken hold of, rubbed, and smooth on the last picture: the little chime rings over the cut
shot('press', 'playh', P.when('press', 'press laid') + 1, 90, push=(12, 42, 60, 171, 1.5), snd=-15, up=18, tail=.3)      # the whole screen first, then in on the hand at the wheel and the needle in the green; through on the ninth beat
say('Make your own trading cards.', 8, 80, y=LOW)
say('Every step is a mini game.', 88, 147, y=LOW, x=-150)      # (clear of the needle)
shot('cut', 'playe', take('playe').when('cut', 'cut pull 3') - 55, 90, crop=BENCH, snd=-14.5, up=18)                  # the lever, the next sheet lined up, the lever again: both stamps on the beat, and all twelve cards at the end
say('The better you play, the better your cards.', 157, 238, y=LOW)
shot('loom', 'playh', P.when('loom', 'loom row 7') - 9, 30, snd=-16, up=18)
shot('bind', 'playh', P.at('bind', 44), 30, snd=-19, up=18)
shot('seal', 'playh', P.when('seal', 'seal 1') - 15, 30, snd=-16, up=18)
shot('forge', 'playc', Pc.when('forge', 'forge strike 1') - 15, 30, snd=-15, up=18, tail=.4)
say('Craft it all by hand.', 248, 352, y=LOW)
shot('staff', 'work4', take('work4').at('work3', 10), 45, snd=-25, crop=(250, 40, 1.5), pan=(2, 0))
say('Or hire some help.', 363, 403)
shot('come', 'crowdh', 124, 75, snd=-25, crop=(420, 360, 1.5))
say('Set your price.', 420, 478)
shot('counter', h, Hk.when('sale', 'sold') - 61, 60, snd=-18, up=18, tail=.5)
shot('busy', 'tillm', take('tillm').at('till', 1), 60, snd=-19, up=18, crop=(480, 258, 2))      # two sales, on the second beat and the fourth
LATE = 120                                                       # the opening is two bars longer than it was: everything after it comes that much later
_say = say
def say(text, a, b, **o): _say(text, a + LATE, b + LATE, **o)
# ---------------------------------------------------------------- 8-15: the shop is yours; and play
shot('decor', 'buildm', Bd.at('build', 8), 120, snd=-21)      # the Build screen itself: a piece set down every second beat
say('Make the shop yours.', 484, 590, x=330, y=915)      # (over the shop, clear of the list)
for i, nm in enumerate(['tavern', 'print', 'grand', 'museum']): shot('style%d' % i, x, X.when('styles', 'style ' + nm) + 1, 15, snd=-23)
shot('models', x, X.when('models', 'level 2') - 13, 60, snd=-22, crop=(290, 40, 1.5))
say('Upgrade every station.', 662, 718)
shot('lynx', 'tablen', Tt.at('ring', 206), 30, snd=-22)
say('And play the game.', 724, 792)
shot('drake', 'tablen', Tt.when('ring', 'drake down') - 13, 45, snd=-20)
shot('clash', 'table', 604, 30, snd=-20)
shot('inferno', 'table', 760, 30, snd=-19)
shot('meteor', 'table', 840, 45, snd=-18)
shot('pack', 'tablen', Tt.when('ring', 'torn') - 6, 30, snd=-20)
shot('epic', 'tablen', Tt.when('ring', 'turned') - 7, 30, snd=-20)
# ---------------------------------------------------------------- 16-17: it stops
shot('short', 'homem', take('homem').m['short']['out'] - 61, 60, snd=-28)
say('But new cards need essence.', 966, 1018, y=850)
shot('lift', d, Dd.at('lift', 14), 90, snd=-24)
say("It's all under your shop.", 1026, 1106, y=812)
# ---------------------------------------------------------------- 18-21: digging
shot('dig', 'digk', Dk.at('dig1', 33), 90, snd=-18)
shot('reveal', 'digk', Dk.at('reveal2', 20), 60, snd=-20)
shot('garden', 'digk', Dk.at('garden', 18), 30, snd=-21)
shot('rails', 'digk', Dk.at('rails', 40), 30, snd=-20)
# ---------------------------------------------------------------- 22-29: gear, fights, bosses
for i, nm in enumerate(['forest', 'desert', 'barrens', 'crystal', 'steppe', 'fungal', 'tundra', 'volcanic']): shot('look%d' % i, lk, take(lk).when('looks', 'look ' + nm) + 8, 7 + i % 2, snd=-20, tail=.05)      # one every half beat
say('Pick your gear.', 1324, 1392)
for nm, a in [('maul', 82), ('bow', 278), ('dagger', 402), ('spark', 1560), ('cannon', Ff.m['cannon']['out'] - 31), ('stampede', 1696), ('cross', 1212), ('starfall', 1434), ('wand', 946), ('spin', 1296)]: shot(nm, f, a, 30, snd=-17)
shot('slime', 'bosss', take('bosss').at('b_slime', 107), 30, snd=-17); say('The Slime King', 1681, 1709, y=50, size=46)      # (down he comes on the beat, and the hero is out from under him)
shot('bear', 'bossw', take('bossw').at('b_wolf', 285), 30, snd=-17); say('The Glacier Heart', 1711, 1739, y=50, size=46)
shot('dragon', 'bossu', take('bossu').at('b_dragon', 240), 36, snd=-17); say('The Cinder Tyrant', 1741, 1797, y=50, size=46)      # (the rings light up on one beat and burst on the next)
# ---------------------------------------------------------------- 30: down it goes, on the beat
shot('falls', 'bossu', take('bossu').when('b_dragon_kill', 'falls') - 24, 69, snd=-15, tail=.6)
# ---------------------------------------------------------------- 31-38: home (the new card shows on the first beat of it)
shot('learn', 'homem', take('homem').when('learn', 'reveal'), 75, snd=-18)
say('Bring it home.', 1866, 1926)
shot('print', 'playh', P.when('rotary', 'rotary lever') - 8, 30, snd=-20)
shot('clean', 'playh', P.at('clean', 34), 30, crop=BENCH, snd=-19, up=18)
shot('big', h, Hk.when('sale2', 'sold') - 61, 60, snd=-18, up=18, tail=.5)
shot('fronts', hh, Hw.when('fronts', 'front 2') - 15, 90, snd=-23)
say('Grow your shop.', 2046, 2122)
shot('tourney', 'tourn', take('tourn').at('tourney2', 4), 60, snd=-25, crop=(270, 200, 1.5), pan=(2, 0))
shot('hall', hh, Hw.when('hall', 'stage 1') - 4, 150, snd=-23)
say('Host tournaments.', 2137, 2185)
say('Build the Grand Card Hall.', 2199, 2298)
# ---------------------------------------------------------------- 39-42: the name
shot('title', sp, take(sp).at('title', 40), 200, fn=lambda fr, k, s: logo(fr, k), fnv='logo3')
say('Make cards. Sell them. Dig deeper.', 2340 + 40, 2340 + 172, y=590, size=80)
_logo = None
def logo(fr, k):
    global _logo
    if _logo is None: _logo = Image.open('/home/claude/tcg-dig/assets/ui/logo.png').convert('RGBA')
    g = np.ones((H, 1, 1), np.float32); yy = np.arange(H) / H; g[:, 0, 0] = 0.55 + 0.45 * np.clip((yy - 0.58) / 0.16, 0, 1); a = min(1.0, k / 8.0); fr = (fr * (1 - a + a * g)).astype(np.uint8)
    u = min(1.0, k / 9.0); s = 4.0 * (1.0 + 0.55 * (1 - ease(u)) - (0.05 * np.sin(min(1.0, max(0.0, (k - 9) / 8.0)) * np.pi) if k > 9 else 0)); im = _logo.resize((int(400 * s), int(96 * s)), Image.NEAREST); fr = lay(fr, np.asarray(im).astype(np.float32) / 255.0, W / 2, 385, ease(min(1.0, k / 5.0)))
    if 9 <= k < 14: fr = (fr + (255.0 - fr) * (14 - k) / 5 * 0.35).astype(np.uint8)
    if k > 174: fr = (fr.astype(np.float32) * ((199 - k) / 25.0)).astype(np.uint8)
    return fr
