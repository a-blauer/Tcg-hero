"""1.23.0: puts the sounds of sounds_foes.py into data/audio_mix.json: how loud each kind is meant to be, and from that and the file itself the gain it is
played at. Touches nothing else in the sheet (never run mix_audio.py: levels have been set by hand since).    python3 foe_levels.py"""
import json, os, re, wave, numpy as np
from kit import kloud
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, '..', '..', 'assets', 'audio'); M = os.path.join(HERE, '..', '..', 'data', 'audio_mix.json')
LEVEL = {'ready': -19.0, 'foe': -20.0, 'shot': -20.0, 'gather': -21.0, 'blast': -14.0, 'v': -19.0}
def read(p): w = wave.open(p); return np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').astype(np.float64) / 32768.0
D = json.load(open(M)); n = 0
for nm, takes in re.findall(r"^@snd\('(\w+)', (\d+)", open(os.path.join(HERE, 'sounds_foes.py')).read(), re.M):
    lv = LEVEL[nm.split('_')[0]]; D['level'][nm] = lv; D['sfx'][nm] = round(lv - kloud(read(os.path.join(A, nm + '.wav'))), 1); D['variants'][nm] = int(takes); n += 1
open(M, 'w').write(json.dumps(D, indent=1, sort_keys=True) + ('\n' if open(M).read().endswith('\n') else '')); print(n, 'sounds')
