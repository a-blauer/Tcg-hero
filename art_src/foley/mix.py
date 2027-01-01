"""The mix: what every sound is, how loud it is heard, and how loud the music and the background of each place are. All of it in one table, so that one can be weighed against another.
    python3 mix.py            works out every gain again from the files as they are, writes data/audio_mix.json and says what it did
    python3 mix.py show       only prints how loud everything is, the loudest first
render.py calls it by itself after it has written sounds.

1.29.1. The player: "our audio needs to be mixed properly - some sounds are much too loud such as the music or ambience underground". What was wrong: a level is how loud a sound is
to be HEARD, but the game asks for most sounds at a half or two thirds of their volume (Sfx.play("hit", 0.6)), and when the sounds were made again that was forgotten. So
everything asked for softly was 5 to 13 dB too quiet, what is asked for at full volume was not, and the music and the caves lay on top of it all. Now the number here is what comes out
at the volume the sound is usually asked for: usual() reads that out of the code.

How the levels go, loudest first (LUFS over the loudest tenth of a second; music and backgrounds over their whole length):
    -16 to -19   what matters most: your own blows, being hit, a level, a win
    -20 to -23   what you are doing: tools, stations, the counter; what an enemy is about to do
    -23 to -27   what goes on around you: their blows, their voices, their shots; the music under it (-25), quieter at night and underground (-28)
    -27 to -33   what is heard all the time: clicks, footsteps; the background of a place (-30 to -39)"""
import sys, os, re, glob, json, wave, subprocess, numpy as np
from kit90 import kloud
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); AUDIO = os.path.join(ROOT, 'assets', 'audio'); MIX = os.path.join(ROOT, 'data', 'audio_mix.json')

# what a kind of sound is made of: percent of it under 120 Hz, to 300, 800, 2000, 5000, 10000 and over. render.py brings every take near to this (kit.shares), so that none is dull
KIND = {
    'weight': [24, 25, 21, 16, 10, 3.5, 0.5], 'blow': [11, 22, 25, 23, 14, 4.5, 0.5], 'wood': [6, 22, 31, 25, 12, 3.5, 0.5], 'stone': [5, 15, 25, 29, 19, 6.5, 0.5], 'metal': [2, 9, 23, 32, 24, 9, 1],
    'paper': [3, 12, 20, 27, 25, 11.5, 1.5], 'air': [2, 9, 22, 33, 25, 8.5, 0.5], 'voice': [3, 15, 34, 31, 13.5, 3, 0.5], 'tune': [4, 17, 33, 28, 14, 3.5, 0.5], 'water': [4, 14, 28, 31, 17, 5.5, 0.5],
    'earth': [7, 18, 27, 28, 15, 4.5, 0.5], 'magic': [4, 15, 29, 30, 17, 4.5, 0.5], 'low': [30, 38, 20, 9, 2.5, 0.5, 0.0], 'own': None }
SHEET = [      # kind, how loud, which
    # good news and bad
    ('tune', -17.5, 'win'), ('tune', -18.5, 'lose tame_ok'), ('own', -19.0, 'work_great'), ('tune', -19.5, 'infuse'), ('own', -20.0, 'work_good'), ('tune', -21.0, 'work_rough heal'), ('low', -20.5, 'tame_fail'),
    ('own', -21.5, 'beat_perfect'), ('tune', -22.5, 'beat_good'), ('own', -24.0, 'checkout'), ('metal', -22.5, 'bell'), ('paper', -20.0, 'hatch'), ('voice', -20.0, 'horn'), ('weight', -19.0, 'blimp'),
    # what you do in a fight, and what is done to you
    ('blow', -16.0, 'crit'), ('metal', -16.5, 'parry'), ('blow', -17.0, 'hit hurt'), ('weight', -16.0, 'boom'), ('weight', -17.5, 'thud cannon'), ('wood', -18.0, 'block'), ('weight', -18.5, 'goo'),
    ('magic', -20.0, 'summon'), ('air', -20.5, 'shoot'), ('magic', -21.0, 'ward'), ('air', -22.0, 'swing_heavy'), ('magic', -22.0, 'cast'), ('metal', -22.0, 'glint'),
    ('weight', -22.5, 'telegraph'), ('air', -22.5, 'bow'), ('air', -23.5, 'swing1 swing2 swing3 dash throw'), ('magic', -24.5, 'spark'), ('wood', -26.5, 'catch ram'), ('wood', -31.0, 'draw'),
    # what an enemy is about to do, does, and sounds like
    ('metal', -22.5, 'ready_blade ready_claw ready_fang'), ('wood', -22.5, 'ready_club ready_spear ready_wood ready_bow ready_beak ready_snap ready_rush'), ('stone', -22.5, 'ready_stone'),
    ('voice', -23.0, 'ready_gulp ready_sting'), ('magic', -23.0, 'ready_ghost ready_magic'),
    ('blow', -24.0, 'foe_bite foe_club foe_jab foe_peck foe_pinch foe_rip'), ('metal', -24.0, 'foe_slash'), ('air', -24.0, 'foe_zip'), ('magic', -24.5, 'foe_chill'), ('weight', -23.0, 'foe_smash foe_whump'),
    ('magic', -26.5, 'gather_crystal gather_earth gather_fire gather_green gather_ice gather_shadow gather_storm'), ('water', -26.5, 'gather_water'),
    ('magic', -26.0, 'shot_fire shot_ice shot_puff shot_spark'), ('paper', -26.0, 'shot_flock'), ('stone', -26.0, 'shot_rock'), ('water', -26.0, 'shot_spit'), ('air', -26.0, 'shot_wind'),
    ('weight', -21.5, 'blast_earth blast_shadow blast_storm'), ('magic', -21.5, 'blast_crystal blast_green blast_ice'), ('water', -21.5, 'blast_water'),
    ('voice', -24.0, 'v_bones v_bug v_bull v_centaur v_crow v_dwarf v_fin v_ghost v_ghoul v_goblin v_imp v_jackal v_lizard v_satyr v_shroom v_straw v_toad v_troll v_walrus'),
    ('voice', -23.0, 'cry_growl cry_rumble cry_bloop'), ('voice', -24.0, 'cry_hiss cry_squeak cry_chirp'), ('weight', -20.0, 'c_die'),
    # gathering
    ('wood', -22.5, 'chop'), ('stone', -22.5, 'mine rock_hit'), ('wood', -23.0, 'chop_board'), ('paper', -27.0, 'rustle'), ('air', -31.0, 'tool_swing'),
    # the shop and its stations
    ('wood', -20.0, 'build'), ('metal', -20.5, 'anvil till'), ('wood', -21.5, 'press seal place'), ('water', -22.5, 'bellows'), ('wood', -23.0, 'equip'), ('paper', -23.0, 'snip'),
    ('water', -23.0, 'plop'), ('own', -23.0, 'pour'), ('wood', -24.0, 'clack fumble'), ('paper', -24.5, 'card'), ('water', -25.5, 'water'), ('paper', -26.0, 'paper'), ('stone', -27.5, 'grind'), ('metal', -28.5, 'ratchet'), ('wood', -28.5, 'grab'),
    # made again for 1.29.2 (set_again.py), each shaped by hand: a coin is thin and a tear is crisp, so they are not weighed like the rest
    ('own', -17.0, 'level_up'), ('own', -19.0, 'reward chest'), ('own', -21.0, 'burst'), ('own', -22.0, 'ray blink c_hurt'), ('own', -23.0, 'confirm coin'), ('own', -25.0, 'pickup'), ('own', -22.0, 'learn'), ('own', -20.5, 'learn_fine'), ('own', -19.0, 'learn_grand'),
    # the windows
    ('low', -22.5, 'error'), ('paper', -26.5, 'ui_open'), ('paper', -27.5, 'ui_close'), ('wood', -28.0, 'ui_click'), ('paper', -38.0, 'ui_hover'),
    # digging under the shop
    ('earth', -22.5, 'dig_soil'), ('earth', -21.5, 'dig_break'), ('stone', -22.5, 'dig_stone'), ('stone', -21.0, 'dig_crack'), ('metal', -20.5, 'dig_gem'), ('wood', -21.5, 'dig_hollow'), ('metal', -29.5, 'cart_roll'), ('metal', -26.0, 'cart_go'), ('own', -17.5, 'cave_in'), ('own', -20.0, 'pack_tear'),
    # feet
    ('own', -31.0, 'step step_stone step_wood step_snow step_wet'), ('own', -31.5, 'step_grass step_sand') ]
MUSIC = {'music_title': -24.0, 'music_night': -28.0, 'music_far_1': -27.5, 'music_far_2': -27.5, 'music_far_3': -27.5, 'music_far_4': -27.5, 'music_bottom': -27.0,
         'music_boss': -23.0, 'music_boss_beast': -23.0, 'music_boss_chief': -23.0, 'music_boss_lord': -22.5, 'music_boss_last': -22.5}; MUSIC_ELSE = -25.5      # (2.3.0: the songs of art_src/music; far: what plays far from the shop, in any layer)
AMB = {'amb_field': -30.0, 'amb_forest': -30.0, 'amb_coast': -30.5, 'amb_rain': -29.5, 'amb_night': -35.0, 'amb_cave': -40.0}
if os.path.exists(os.path.join(HERE, 'amb_dig.py')): AMB.update({n: -40.0 for n in ['amb_dig_roots', 'amb_dig_barrow', 'amb_dig_caps', 'amb_dig_cracks', 'amb_dig_sand', 'amb_dig_bones', 'amb_dig_glass', 'amb_dig_ice', 'amb_dig_deep']}, amb_dig_shore=-38.5, amb_dig_fen=-39.5, amb_dig_fire=-39.0)      # (the digging game: each layer's own)
DUCK = ['level_up', 'win', 'lose', 'tame_ok', 'reward']                     # the music steps back for these, as long as they last
LEVEL = {n: lv for _, lv, L in SHEET for n in L.split()}; SORT = {n: k for k, _, L in SHEET for n in L.split()}

# the volume a sound is asked for at, where the code works it out while playing, or where one place asks for it far more often than the others (your blows)
BY = {'cart_roll': 0.32, 'step': 0.37, 'hit': 0.8, 'crit': 0.8,  'spark': 0.8, 'cannon': 0.85, 'anvil': 0.5, 'work_good': 0.6, 'work_great': 0.6, 'work_rough': 0.6, 'step_': 0.37, 'ready_': 0.8, 'foe_': 0.65, 'gather_': 0.6, 'shot_': 0.53, 'blast_': 0.45, 'v_': 0.65, 'cry_': 0.65}
_asks = None
def asks():
    """name -> every volume the game's code asks for it at."""
    global _asks
    if _asks is None:
        _asks = {}
        for p in glob.glob(os.path.join(ROOT, 'src', '*.gd')):
            s = open(p).read()
            for find, at, vol, usual_ in ((r'Sfx\.play\(', 0, 1, 1.0), (r'(?<![\w.])_snd\(', 1, 2, 0.6)):
                for m in re.finditer(find, s):
                    if s[max(0, m.start() - 5):m.start()] == 'func ': continue
                    i = m.end(); depth = 1; part = ['']
                    while i < len(s) and depth > 0:
                        c = s[i]; depth += (c in '([{') - (c in ')]}')
                        if depth == 0: break
                        if c == ',' and depth == 1: part.append('')
                        else: part[-1] += c
                        i += 1
                    if len(part) <= at: continue
                    f = re.sub(r'[!=]=\s*"[^"]*"', '', re.sub(r'\[[^\]]*\]', '', part[at]))      # not the lists and comparisons a name is chosen by
                    try: v = [float(part[vol])] if len(part) > vol else [usual_]
                    except ValueError: v = []
                    for n in re.findall(r'"([a-z_0-9]+)"', f): _asks.setdefault(n, []).extend(v)
    return _asks
def usual(n):
    if n in BY: return BY[n]
    for k, v in BY.items():
        if k.endswith('_') and n.startswith(k): return v
    return float(np.median(asks().get(n) or [1.0]))
def db(x): return 20 * np.log10(x)
def gain(n, x): return LEVEL[n] - kloud(x) - db(usual(n))
def read(p): w = wave.open(p); return np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float64) / 32768
def long(p):
    """How loud a piece of music or a background is over its whole length."""
    t = subprocess.run(['ffmpeg', '-nostats', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.search(r'I:\s+(-?[0-9.]+) LUFS', t[t.rindex('Summary'):]).group(1))
def write(slow=True):
    """data/audio_mix.json from the files as they are. slow: the music and the backgrounds measured again too."""
    D = json.load(open(MIX)); D['sfx'] = {}; D['level'] = {}; D['ask'] = {}; D['variants'] = {}; bad = []
    for n in sorted(LEVEL):
        p = os.path.join(AUDIO, n + '.wav')
        if not os.path.exists(p): continue
        x = read(p); g = round(gain(n, x), 1); D['sfx'][n] = g; D['level'][n] = LEVEL[n]; D['ask'][n] = round(usual(n), 2); k = 1      # (ask: the volume it is usually asked for at: the tests work out from these what is really heard)
        while os.path.exists(os.path.join(AUDIO, '%s_%d.wav' % (n, k + 1))): k += 1
        if k > 1: D['variants'][n] = k
        if not -14.0 <= g <= 12.0: bad.append((n, g))
        if n in DUCK: D['duck'][n] = round(len(x) / 44100, 1)
    if slow:
        D['music'] = {}; D['amb'] = {}; D['long'] = {}
        for p in sorted(glob.glob(os.path.join(AUDIO, 'music_*.ogg'))): n = os.path.basename(p)[:-4]; D['long'][n] = MUSIC.get(n, MUSIC_ELSE); D['music'][n] = round(D['long'][n] - long(p), 1)
        for n, lv in AMB.items(): D['long'][n] = lv; D['amb'][n] = round(lv - long(os.path.join(AUDIO, n + '.ogg')), 1)
    open(MIX, 'w').write(json.dumps(D, indent=1, sort_keys=True) + '\n')
    lost = sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(AUDIO, '*.wav')) if re.sub(r'_\d+$', '', os.path.basename(p)[:-4]) not in LEVEL)
    if bad: print('out of range (-14 to +12 dB):', bad)
    if lost: print('in assets/audio, but not in the table:', lost)
    return D
if __name__ == '__main__':
    if 'show' not in sys.argv: D = write(); print('music', D['music']); print('backgrounds', D['amb'])
    else: D = json.load(open(MIX))
    for n in sorted(D['sfx'], key=lambda n: -LEVEL[n]): v = asks().get(n) or [usual(n)]; print('%-15s %6.1f   asked for at %.2f (%.2f to %.2f, %d places)   gain %+5.1f' % (n, LEVEL[n], usual(n), min(v), max(v), len(v), D['sfx'][n]))
