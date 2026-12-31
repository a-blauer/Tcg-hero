"""Puts the sounds of sounds_dig.py into data/audio_mix.json, as foe_levels.py does for its own.    python3 dig_levels.py"""
import json, os, re, wave, numpy as np
from kit import kloud
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..', '..', 'assets', 'audio'); M = os.path.join(HERE, '..', '..', 'data', 'audio_mix.json')
LEVEL = {'pack_tear': -16.0}
def read(p): w = wave.open(p); return np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').astype(np.float64) / 32768.0
D = json.load(open(M)); n = 0
for nm, takes in re.findall(r"^@snd\('(\w+)', (\d+)", open(os.path.join(HERE, 'sounds_dig.py')).read(), re.M):
    lv = LEVEL[nm]; D['level'][nm] = lv; D['sfx'][nm] = round(lv - kloud(read(os.path.join(A, nm + '.wav'))), 1); D['variants'][nm] = int(takes); n += 1
open(M, 'w').write(json.dumps(D, indent=1, sort_keys=True) + ('\n' if open(M).read().endswith('\n') else '')); print(n, 'sounds')
