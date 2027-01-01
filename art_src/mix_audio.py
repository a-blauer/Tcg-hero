"""The mix sheet. Measures every sound in assets/audio and writes data/audio_mix.json, which src/sfx.gd plays from.

    cd art_src && python3 mix_audio.py            # write the sheet and print it
    python3 mix_audio.py --scenes                 # also bounce three stretches of play offline and measure them like a broadcast

How the levels are set (the usual practice for games; see the notes in NOTES.md for where each figure comes from):
  * Every one-shot is measured the way the ear hears it: K-weighted (ITU-R BS.1770) energy in its loudest tenth of a second.
  * Each sound has a target for the kind of thing it is. The order, loudest first: rewards and the player's own blows; the world
    hitting back; tools; stations at work; the interface; footsteps and leaves. Music sits about 8 dB under the blows as a bed,
    ambience under the music.
  * The code already says, at each place a sound is played, "a bit louder" or "a bit softer" (the number after the name). The sheet
    reads those numbers, takes the usual one for each sound, and sets the sound's gain so that the usual one lands on the target.
  * Music and ambience are measured over their whole length (integrated loudness) and brought to one level each, so that no track
    is louder than another.
"""
import sys, os, re, glob, json, subprocess, numpy as np
from sfxkit import *
SRC = '../src'; AUD = '../assets/audio'; OUT = '../data/audio_mix.json'

# ---------------------------------------------------------------- what each sound is for, and how loud that kind of thing should be
TARGET = {
    # rewards and jingles: rare, and the point of the moment
    'level_up': -16, 'win': -16, 'lose': -17, 'tame_ok': -16, 'tame_fail': -19, 'reward': -17, 'infuse': -17, 'hatch': -19,
    # the player's blows and what answers them: what your hands are doing has to be heard over everything else
    'hit': -16, 'crit': -15, 'parry': -15, 'block': -17, 'hurt': -15, 'thud': -16, 'boom': -14, 'shoot': -19, 'summon': -18, 'heal': -18,
    'swing1': -23, 'swing2': -23, 'swing3': -22, 'swing_heavy': -21, 'dash': -23, 'blink': -20, 'ward': -19, 'telegraph': -21, 'glint': -20,
    # 1.12.0: the bows, axes, cannons and magic (a shot is heard twice a second, so none is loud; the big moments are)
    'bow': -20, 'draw': -28, 'throw': -22, 'catch': -24, 'cannon': -16, 'goo': -17, 'ram': -25, 'cast': -21, 'spark': -24, 'burst': -17, 'ray': -18,
    # creatures
    'cry_growl': -20, 'cry_chirp': -22, 'cry_hiss': -22, 'cry_bloop': -20, 'cry_rumble': -19, 'cry_squeak': -22, 'c_hurt': -21, 'c_die': -18,
    # tools and the world
    'chop': -18, 'mine': -18, 'build': -19, 'anvil': -18, 'place': -20, 'chest': -17, 'blimp': -18, 'equip': -22, 'step': -29, 'rustle': -26,
    # the stations: one finished stroke is a sound, the ticks while you work are texture
    'press': -19, 'bellows': -21, 'snip': -20, 'seal': -19, 'clack': -22, 'fumble': -22, 'plop': -22, 'pour': -21, 'card': -24,
    'paper': -25, 'water': -25, 'grind': -26, 'ratchet': -27, 'grab': -28,
    'work_great': -16, 'work_good': -17, 'work_rough': -19, 'beat_good': -19, 'beat_perfect': -18,
    # the interface: heard hundreds of times an hour, so small
    'ui_click': -27, 'ui_hover': -35, 'ui_open': -24, 'ui_close': -25, 'error': -21, 'confirm': -22, 'coin': -20, 'till': -18, 'bell': -22, 'pickup': -22,
}
LIFT = 2.0                                                           # the whole mix, up or down together. Set so that a fight comes out near -18 to -19 LUFS with the sliders untouched:
                                                                     # between what consoles ask for at home (-24) and what handhelds ask for (-18)
TARGET = {k: v + LIFT for k, v in TARGET.items()}
MUSIC_TARGET = -24.0 + LIFT                                          # integrated LUFS of every track, sliders untouched
AMB_TARGET = {'amb_rain': -30.0 + LIFT, 'amb_coast': -31.0 + LIFT}; AMB_DEFAULT = -33.0 + LIFT
DUCK = {'level_up': 2.2, 'win': 2.4, 'lose': 2.3, 'tame_ok': 2.0, 'reward': 1.2}      # jingles the music steps back for, and for how long (seconds)
USUAL = {'cry_growl': 0.45, 'cry_chirp': 0.45, 'cry_hiss': 0.45, 'cry_bloop': 0.45, 'cry_rumble': 0.45, 'cry_squeak': 0.45, 'work_great': 0.6, 'work_good': 0.6, 'work_rough': 0.6}   # played by a name worked out at run time

def call_volumes():
    """Every Sfx.play(...) in the game's code: name -> the volumes it is asked for. Handles `"a" if x else "b", 0.6` (both get 0.6)."""
    vols = {}
    for p in glob.glob(SRC + '/*.gd'):
        src = open(p).read()
        for m in re.finditer(r'Sfx\.play\(', src):
            i = m.end(); depth = 1; parts = ['']
            while i < len(src) and depth > 0:
                c = src[i]
                if c in '([{': depth += 1
                elif c in ')]}': depth -= 1
                if depth == 0: break
                if c == ',' and depth == 1: parts.append('')
                else: parts[-1] += c
                i += 1
            first = re.sub(r'\[[^\]]*\]', '', parts[0]); first = re.sub(r'[!=]=\s*"[^"]*"', '', first)      # not the lists and comparisons a name is chosen by
            names = re.findall(r'"([a-z_0-9]+)"', first)
            try: v = float(parts[1]) if len(parts) > 1 else 1.0
            except ValueError: v = None                                  # a volume worked out at run time: says nothing about the usual one
            for nm in names:
                if v is not None: vols.setdefault(nm, []).append(v)
                else: vols.setdefault(nm, [])
    return {k: (v if v else [1.0]) for k, v in vols.items()}

def integrated(path):
    out = subprocess.run(['ffmpeg', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    tail = out[out.rindex('Summary'):]
    return float(re.search(r'I:\s+(-?[0-9.]+) LUFS', tail).group(1)), float(re.search(r'LRA:\s+(-?[0-9.]+) LU', tail).group(1)), float(re.search(r'Peak:\s+(-?[0-9.]+) dBFS', tail).group(1))

def build():
    vols = call_volumes(); files = sorted(os.path.basename(p)[:-4] for p in glob.glob(AUD + '/*.wav'))
    takes = {}
    for f in files:
        m = re.match(r'(.+)_(\d)$', f)
        if m and m.group(1) in files: takes[m.group(1)] = max(takes.get(m.group(1), 1), int(m.group(2)))
    sheet = {'sfx': {}, 'level': {}, 'music': {}, 'amb': {}, 'variants': takes, 'duck': DUCK}; rows = []; missing = sorted(set(vols) - set(files)); unused = []
    for f in files:
        if re.match(r'(.+)_(\d)$', f) and re.match(r'(.+)_(\d)$', f).group(1) in files: continue
        names = [f] + ['%s_%d' % (f, i) for i in range(2, takes.get(f, 1) + 1)]
        L = float(np.mean([loud(read_wav('%s/%s.wav' % (AUD, n))) for n in names])); pk = max(20 * np.log10(np.abs(read_wav('%s/%s.wav' % (AUD, n))).max() + 1e-9) for n in names)
        v = sorted(vols.get(f, [USUAL.get(f, 1.0)])); usual = USUAL.get(f, float(np.median(v))); target = TARGET.get(f)
        if f not in vols and f not in USUAL: unused.append(f)
        if target is None: target = -20; print('  (no target set for %s: using -20)' % f)
        g = target - L - 20 * np.log10(usual); sheet['sfx'][f] = round(g, 1); sheet['level'][f] = target        # level: how loud it is meant to be at its usual volume (LUFS, its loudest tenth of a second)
        rows.append((f, len(names), L, usual, v[0], v[-1], target, g, pk + g + 20 * np.log10(v[-1]), centroid(read_wav('%s/%s.wav' % (AUD, f)))))
    for p in sorted(glob.glob(AUD + '/music_*.ogg')):
        I, lra, pk = integrated(p); sheet['music'][os.path.basename(p)[:-4]] = round(MUSIC_TARGET - I, 1); rows.append((os.path.basename(p)[:-4], 1, I, 1, 1, 1, MUSIC_TARGET, MUSIC_TARGET - I, pk + MUSIC_TARGET - I, lra))
    for p in sorted(glob.glob(AUD + '/amb_*.ogg')):
        n = os.path.basename(p)[:-4]; I, lra, pk = integrated(p); t = AMB_TARGET.get(n, AMB_DEFAULT); sheet['amb'][n] = round(t - I, 1); rows.append((n, 1, I, 1, 1, 1, t, t - I, pk + t - I, lra))
    json.dump(sheet, open(OUT, 'w'), indent=1, sort_keys=True)
    print('%-13s takes  file    usual  (asked for)   target   gain   peak at its loudest   centre' % 'sound')
    for r in rows: print('%-13s %3d   %6.1f   %4.2f  (%4.2f-%4.2f)   %5.0f  %+6.1f   %+6.1f dBFS         %6.0f' % r)
    print('written %s: %d sounds (%d with more than one take), %d music tracks, %d ambiences' % (OUT, len(sheet['sfx']), len(takes), len(sheet['music']), len(sheet['amb'])))
    if missing: print('PLAYED BUT NOT ON DISK:', missing)
    if unused: print('on disk but never played by name:', unused)
    return sheet, vols

# ---------------------------------------------------------------- bouncing a stretch of play, to measure the whole mix
def scene(sheet, name, music, amb, events, secs=40.0, seed=1):
    """events: [(sound, how many times in the stretch, volume the code passes)], scattered over the stretch the way play scatters them."""
    rs = np.random.RandomState(seed); n = int(SR * secs); bus = np.zeros((n, 2))
    def ogg(nm, gain_db):
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '%s/%s.ogg' % (AUD, nm), '-ac', '2', '-ar', str(SR), '/tmp/_s.wav'], check=True)
        import wave; w = wave.open('/tmp/_s.wav'); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64).reshape(-1, 2) / 32768.0
        x = np.tile(x, (int(np.ceil(n / len(x))), 1))[:n]; return x * 10 ** (gain_db / 20.0)
    if music: bus += ogg(music, sheet['music'][music])
    if amb: bus += ogg(amb, sheet['amb'][amb])
    for snd, count, vol in events:
        for i in range(count):
            k = 1 + rs.randint(sheet['variants'].get(snd, 1)); x = read_wav('%s/%s.wav' % (AUD, snd if k == 1 else '%s_%d' % (snd, k))) * 10 ** (sheet['sfx'][snd] / 20.0) * vol
            at = rs.randint(0, n - len(x)); bus[at:at + len(x)] += x[:, None]                    # effects play in the middle: the same in both ears
    over = float(np.mean(np.abs(bus) > 0.89)); bus = np.clip(bus, -0.89, 0.89) * 0.8           # the limiter at -1 dB, then the master slider where it sits by default
    w = (bus * 32767).astype('<i2'); import wave
    f = wave.open('/tmp/_scene.wav', 'wb'); f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes(w.tobytes()); f.close()
    I, lra, pk = integrated('/tmp/_scene.wav'); print('SCENE %-28s integrated %6.1f LUFS, range %4.1f LU, peak %5.1f dBFS, held by the limiter %.3f%% of the time' % (name, I, lra, pk, over * 100))
    return I

if __name__ == '__main__':
    sheet, vols = build()
    if '--scenes' in sys.argv:
        scene(sheet, 'a fight in the open', 'music_topsoil', 'amb_field', [('swing1', 14, 0.5), ('swing3', 6, 0.9), ('hit', 16, 0.8), ('crit', 3, 0.8), ('hurt', 3, 0.8), ('c_die', 5, 0.6), ('cry_growl', 6, 0.45), ('dash', 6, 0.6), ('step', 60, 0.35), ('pickup', 5, 0.5), ('thud', 3, 0.5), ('telegraph', 8, 0.35)])
        scene(sheet, 'the boss', 'music_boss', 'amb_cave', [('swing1', 16, 0.5), ('swing_heavy', 6, 0.9), ('hit', 18, 0.8), ('crit', 4, 0.8), ('hurt', 5, 0.8), ('boom', 4, 0.7), ('thud', 8, 0.6), ('dash', 10, 0.6), ('block', 4, 0.8), ('parry', 1, 0.9), ('step', 50, 0.35), ('heal', 1, 1.0), ('telegraph', 10, 0.35)])
        scene(sheet, 'working the card press', 'music_town', '', [('grab', 8, 0.4), ('paper', 10, 0.5), ('ratchet', 40, 0.25), ('press', 4, 0.5), ('card', 6, 0.5), ('snip', 4, 0.8), ('clack', 5, 0.5), ('work_good', 2, 0.6), ('work_great', 1, 0.6), ('ui_click', 6, 1.0), ('fumble', 2, 0.4)])
        scene(sheet, 'minding the shop', 'music_town', '', [('bell', 3, 0.5), ('till', 3, 0.9), ('ui_click', 14, 1.0), ('ui_open', 4, 0.6), ('ui_close', 3, 0.5), ('place', 3, 1.0), ('coin', 2, 1.0), ('step', 40, 0.35), ('reward', 1, 0.6), ('confirm', 2, 0.6)])
        scene(sheet, 'music alone (town)', 'music_town', '', [])
        scene(sheet, 'music alone (day)', 'music_topsoil', 'amb_field', [])
