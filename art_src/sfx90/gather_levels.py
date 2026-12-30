"""Puts the sounds of sounds_gather.py into data/audio_mix.json, as foe_levels.py does for its own (never run mix_audio.py).    python3 gather_levels.py"""
import json, os, re, wave, numpy as np
from kit import kloud
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..', '..', 'assets', 'audio'); M = os.path.join(HERE, '..', '..', 'data', 'audio_mix.json')
LEVEL = {'chop': -23.5, 'mine': -24.5, 'tool_swing': -28.0, 'checkout': -20.0, 'chop_board': -16.0, 'rock_hit': -16.0}
def read(p): w = wave.open(p); return np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').astype(np.float64) / 32768.0
D = json.load(open(M)); src = open(os.path.join(HERE, 'sounds_gather.py')).read() + open(os.path.join(HERE, 'sounds_life.py')).read(); n = 0
for nm, lv in LEVEL.items():
    takes = re.search(r"^@snd\('%s'(?:, (\d+))?" % nm, src, re.M).group(1); D['level'][nm] = lv; D['sfx'][nm] = round(lv - kloud(read(os.path.join(A, nm + '.wav'))), 1); n += 1
    if takes and int(takes) > 1: D['variants'][nm] = int(takes)
open(M, 'w').write(json.dumps(D, indent=1, sort_keys=True) + ('\n' if open(M).read().endswith('\n') else '')); print(n, 'sounds')
