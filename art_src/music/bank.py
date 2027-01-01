"""The instruments of the soundtrack (2.3.0): recordings of real ones, all given to the public domain (CC0).

    git clone --filter=blob:none https://github.com/sgossner/VSCO-2-CE                    strings, winds, brass, harp, piano, drums (Versilian Studios, Ivy Audio)
    git clone --depth 1 https://github.com/sgossner/VCSL                                  folk harp, kalimbas, bells, mallets, recorder, ocarina, hand drums
    git clone --depth 1 https://github.com/freepats/spanish-classical-guitar              a classical guitar (roberto@zenvoid.org)

python3 bank.py NAME... takes what is listed under NAME out of them and writes /home/claude/samples/bank/NAME.npz (MUSIC_BANK): every note cut to its first sound, its real pitch
measured (so that it can be played in tune), and all notes of an instrument brought to one loudness, so that a tune doesn't jump from string to string. The songs need only the bank.
Last of all true() goes over every note from its first moment to its last ("some of the notes slip"): what drifts is brought into tune, and it is written down when the note is really there."""
import glob, os, re, struct, subprocess, sys
import numpy as np
from numba import njit
from scipy.signal import resample_poly, butter, sosfilt
from scipy.ndimage import uniform_filter1d
SR = 44100
ROOT = os.environ.get('MUSIC_REC', '/home/claude/samples'); BANK = os.environ.get('MUSIC_BANK', '/home/claude/samples/bank')
NAMES = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}

def read(p):
    """A recording as float32, two channels, 44.1 kHz."""
    if p.endswith('.flac'):
        x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, '<f4').reshape(-1, 2); return x.astype(np.float32)
    b = open(p, 'rb').read(); i = b.find(b'fmt '); fmt, ch, sr, _, _, bits = struct.unpack('<HHIIHH', b[i + 8:i + 24]); j = b.find(b'data', i); n = struct.unpack('<I', b[j + 4:j + 8])[0]; d = b[j + 8:j + 8 + n]
    w = bits // 8 * ch; d = d[:len(d) // w * w]
    if fmt == 3 or (fmt == 65534 and bits == 32): x = np.frombuffer(d, '<f4').astype(np.float32)
    elif bits == 16: x = np.frombuffer(d, '<i2').astype(np.float32) / 32768
    elif bits == 24: a = np.frombuffer(d, np.uint8).reshape(-1, 3).astype(np.int32); x = ((a[:, 0] | a[:, 1] << 8 | a[:, 2] << 16) << 8 >> 8).astype(np.float32) / 8388608
    elif bits == 32: x = np.frombuffer(d, '<i4').astype(np.float32) / 2147483648
    else: raise ValueError(p)
    x = x.reshape(-1, ch)
    if ch == 1: x = np.repeat(x, 2, axis=1)
    x = x[:, :2]
    if sr != SR: g = np.gcd(sr, SR); x = resample_poly(x, SR // g, sr // g, axis=0).astype(np.float32)
    return x

def note_of(name):
    """The last note name in a file's name, as a MIDI number with C4 = 60 (the octave may be off: see octave below)."""
    m = re.findall(r'(?<![A-Za-z])([A-Ga-g])([#b]?)(-?\d)(?![0-9])', name)
    if not m: return None
    k, a, o = m[0]; return NAMES[k.upper()] + {'#': 1, 'b': -1, '': 0}[a] + 12 * (int(o) + 1)

def pitch(x, near, span=0.8):
    """How far a note is from where it should be, in cents: the best fit of its first harmonics, within `span` semitones either way."""
    m = x.mean(axis=1); a = int(.12 * SR); b = min(len(m), a + int(1.3 * SR)); y = m[a:b]
    if len(y) < SR // 6: y = m[:max(len(m), 1)]
    n = 1 << 19; sp = np.abs(np.fft.rfft(y * np.hanning(len(y)), n)); f = np.arange(len(sp)) * SR / n
    cents = np.arange(-span * 100, span * 100 + 1, 2.0); f0 = 440 * 2 ** ((near - 69) / 12); best = np.zeros(len(cents))
    for h in (1, 2, 3, 4, 5, 6):
        fh = f0 * h * 2 ** (cents / 1200)
        if fh[-1] > SR * .45: break
        best += np.log1p(40 * sp[np.minimum((fh / (SR / n)).round().astype(int), len(sp) - 1)] / (sp.max() + 1e-9)) / h ** .5
    return float(cents[int(best.argmax())])

def octave(items):
    """By how many octaves the names of a set are off: what fits the recordings best, over all of them."""
    score = {}
    for o in (-1, 0, 1, 2):
        t = 0.0
        for k, x in items[:: max(1, len(items) // 8)]:
            m = x.mean(axis=1); a = int(.15 * SR); y = m[a:a + int(.8 * SR)]
            if len(y) < 2000: continue
            n = 1 << 17; sp = np.abs(np.fft.rfft(y * np.hanning(len(y)), n)); f0 = 440 * 2 ** ((k + 12 * o - 69) / 12)
            amp = lambda fr: sp[max(0, int(fr * .985 * n / SR)):int(fr * 1.015 * n / SR) + 2].max() if fr < SR * .48 else 0.0
            on = sum(amp(f0 * h) for h in (1, 2, 3, 4, 5)); off = sum(amp(f0 * (h + .5)) for h in (0, 1, 2, 3)); low = amp(f0 * .5)
            t += np.log((amp(f0) * 1.4 + on * .6 + 1e-9) / (off + low + .02 * sp.max() + 1e-9))
        score[o] = t
    return max(score, key=score.get)

def loud(x, held):
    """How loud a note is heard: over its held part, or over its first third of a second."""
    sos = butter(2, [180, 7000], 'bandpass', fs=SR, output='sos'); y = sosfilt(sos, x.mean(axis=1))
    a, b = (int(.25 * SR), int(1.8 * SR)) if held else (0, int(.35 * SR)); y = y[a:b] if len(y) > a + 1000 else y; return float(np.sqrt((y ** 2).mean()) + 1e-9)

V, C = ROOT + '/vsco/repo/', ROOT + '/vcsl/'
# name: [folder, what the file names must hold, held, layers (words in the name, from soft to loud), longest in seconds, what else]
SETS = {
    'violins': [V + 'Strings/Violin Section/susVib', '', True, ['_v1', '_v2'], 9, {}],
    'violins_spic': [V + 'Strings/Violin Section/Spic', '', False, ['_v1', '_v2'], 1.5, {}],
    'violins_pizz': [V + 'Strings/Violin Section/Pizz', '', False, ['_v1', '_v2'], 2.5, {}],
    'violins_trem': [V + 'Strings/Violin Section/Trem', '', True, ['_v1', '_v2'], 7, {}],
    'violas': [V + 'Strings/Viola Section/susvib', '', True, ['_v1', '_v2'], 9, {}],
    'violas_spic': [V + 'Strings/Viola Section/spic', '', False, ['_v1', '_v2'], 1.5, {}],
    'violas_pizz': [V + 'Strings/Viola Section/pizz', '', False, ['_v1', '_v2'], 2.5, {}],
    'cellos': [V + 'Strings/Cello Section/susvib', '', True, ['_v1', '_v3'], 9, {}],
    'cellos_spic': [V + 'Strings/Cello Section/spic', '', False, ['_v1', '_v2'], 1.5, {}],
    'cellos_pizz': [V + 'Strings/Cello Section/pizzT', '', False, ['_v1', '_v2'], 3, {}],
    'violas_trem': [V + 'Strings/Viola Section/trem', '', True, ['_v1', '_v2'], 7, {}],
    'organ': [V + 'Keys/Organ/Quiet', '', True, [''], 9, {}],
    'cellos_trem': [V + 'Strings/Cello Section/trem', '', True, ['_v1', '_v3'], 7, {}],
    'bass': [V + 'Strings/Solo Contrabass/SusVib', '', True, ['_v1', '_v3'], 9, {}],
    'bass_pizz': [V + 'Strings/Solo Contrabass/Pizz', '', False, ['_v1', '_v3'], 4, {}],
    'bass_spic': [V + 'Strings/Solo Contrabass/Spic', '', False, ['_v1', '_v3'], 1.5, {}],
    'violin': [V + 'Strings/Solo Violin/Arco Vib', '', True, ['_p', '_f'], 9, {}],
    'concert_harp': [V + 'Strings/Harp', '', False, [''], 6, {}],
    'flute': [V + 'Woodwinds/Flute/susvib', '', True, [''], 8, {}],
    'flute_plain': [V + 'Woodwinds/Flute/susNV', '', True, ['_v1', '_v2|_v3'], 8, {}],
    'flute_stac': [V + 'Woodwinds/Flute/stac', '', False, ['_v1', '_v2', '_v3'], 1, {}],
    'piccolo': [V + 'Woodwinds/Piccolo/Sus', '', True, [''], 7, {}],
    'oboe': [V + 'Woodwinds/Oboe/Vib', '', True, ['_v1', '_v3'], 8, {}],
    'oboe_stac': [V + 'Woodwinds/Oboe/Stacc', '', False, [''], 1, {}],
    'clarinet': [V + 'Woodwinds/Clarinet/susLong', '', True, ['_v1', '_v2', '_v3'], 8, {}],
    'clarinet_stac': [V + 'Woodwinds/Clarinet/stac', '', False, ['_v1', '_v2', '_v3'], 1, {}],
    'bassoon': [V + 'Woodwinds/Bassoon/vib', '', True, ['_v1', '_v2'], 8, {}],
    'bassoon_stac': [V + 'Woodwinds/Bassoon/stac', '', False, ['_v1', '_v2'], 1, {}],
    'horn': [V + 'Brass/F Horn/sus', '', True, ['_v1', '_v2', '_v3', '_v4'], 8, {}],
    'horn_stac': [V + 'Brass/F Horn/stac', '', False, ['_v1', '_v2', '_v3'], 1.2, {}],
    'trumpet': [V + 'Brass/Trumpet/susvib', '', True, ['_v1', '_v2', '_v3'], 7, {}],
    'trumpet_stac': [V + 'Brass/Trumpet/stac', '', False, ['_v1', '_v2', '_v3'], 1.2, {}],
    'trombone': [V + 'Brass/Tenor Trombone/sus', '', True, ['_v1', '_v2', '_v3'], 7, {}],
    'trombone_stac': [V + 'Brass/Tenor Trombone/stac', '', False, ['_v1', '_v2', '_v3'], 1.2, {}],
    'tuba': [V + 'Brass/Tuba/sus', '', True, ['_v1', '_v2', '_v3'], 7, {}],
    'tuba_stac': [V + 'Brass/Tuba/stac', '', False, ['_v1', '_v2', '_v3'], 1.2, {}],
    'piano': [V + 'Keys/Upright Nr1', '', False, ['_pp', '_mf', '_f'], 7, {}],
    'harp': [C + 'Chordophones/Composite Chordophones/Folk Harp', '', False, ['_v2', '_v3'], 5, {}],
    'tranh': [C + 'Chordophones/Zithers/Dan Tranh/Normal', '', False, ['_mf', '_f_', '_ff'], 5, {}],
    'psaltery': [C + 'Chordophones/Zithers/Psaltery, Bowed and Plucked/LongBow', '', True, [''], 6, {}],
    'psaltery_pluck': [C + 'Chordophones/Zithers/Psaltery, Bowed and Plucked/Pluck', '', False, [''], 4, {}],
    'strumstick': [C + 'Chordophones/Composite Chordophones/Strumstick/Finger', '', False, ['vl1', 'vl2', 'vl3'], 4, {}],
    'glock': [C + 'Idiophones/Struck Idiophones/Glockenspiel', '', False, ['soft', 'medium', 'loud'], 4, {}],
    'marimba': [C + 'Idiophones/Struck Idiophones/Marimba', '', False, ['soft', 'med', 'loud'], 3, {}],
    'vibes': [C + 'Idiophones/Struck Idiophones/Vibraphone/Soft Mallets', '', False, ['_v1', '_v2'], 7, {}],
    'vibes_bowed': [C + 'Idiophones/Struck Idiophones/Vibraphone/Bowed', '', True, [''], 9, {}],
    'xylo': [C + 'Idiophones/Struck Idiophones/Xylophone/Soft Mallets', '', False, [''], 2, {}],
    'chimes': [C + 'Idiophones/Struck Idiophones/Hand Chimes', '', False, [''], 7, {}],
    'tubes': [C + 'Idiophones/Struck Idiophones/Tubular Bells 1', '', False, ['_p', '_f|_ff|_fff'], 8, {}],
    'balafon': [C + 'Idiophones/Struck Idiophones/Balafon/Soft Mallet', '', False, [''], 3, {}],
    'kalimba': [C + 'Idiophones/Plucked Idiophones/Kalimba, Kenya', '', False, [''], 4, {}],
    'kalimba_low': [C + 'Idiophones/Plucked Idiophones/Kalimba, Tanzania', '', False, [''], 4, {}],
    'mbira': [C + 'Idiophones/Plucked Idiophones/Mbira dzaVadzimu Nyamaropa, Zimbabwe, Low B', '', False, [''], 4, {}],
    'recorder': [C + 'Aerophones/Edge-blown Aerophones/Baroque Bass Recorder/SusVib', '', True, [''], 7, {}],
    'ocarina': [C + 'Aerophones/Edge-blown Aerophones/Ocarina, Small/Sustain', '', True, [''], 7, {}],
    'guitar': [ROOT + '/guitar/samples', '', False, [''], 6, {}],
}

P, D, I = V + 'Percussion/', C + 'Membranophones/Struck Membranophones/', C + 'Idiophones/Struck Idiophones/'
# name: [the takes of each loudness, from soft to loud], how long at most
KIT = {
    'frame_low': [[D + 'Frame Drum/HDrumL_Hit_v2_*'], [D + 'Frame Drum/HDrumL_Hit_v3_*'], 3], 'frame_high': [[D + 'Frame Drum/HDrumS_Hit_v2_*'], [D + 'Frame Drum/HDrumS_Hit_v3_*'], 3],
    'frame_mute': [[D + 'Frame Drum/HDrumS_HitMuted_v2_*'], [D + 'Frame Drum/HDrumS_HitMuted_v3_*'], 1], 'frame_hand': [[D + 'Frame Drum/HDrumL_Hand_*'], 2],
    'dum': [[D + 'Darbuka/Darbuka_1_hit_vl1_*'], [D + 'Darbuka/Darbuka_1_hit_vl2_*'], 1.5], 'tek': [[D + 'Darbuka/Darbuka_3_hit_vl1_*'], [D + 'Darbuka/Darbuka_3_hit_vl2_*'], 1], 'ka': [[D + 'Darbuka/Darbuka_5_hit_vl1_*'], [D + 'Darbuka/Darbuka_5_hit_vl2_*'], 1], 'dark': [[D + 'Darbuka/Darbuka_2_hit_vl1_*'], [D + 'Darbuka/Darbuka_2_hit_vl2_*'], 1],
    'bongo_h': [[D + 'Bongos/BongoH_Hit1_v1_*'], [D + 'Bongos/BongoH_Hit1_v2_*'], [D + 'Bongos/BongoH_Hit1_v3_*'], 1], 'bongo_l': [[D + 'Bongos/BongoL_Hit1_v1_*'], [D + 'Bongos/BongoL_Hit1_v2_*'], [D + 'Bongos/BongoL_Hit1_v3_*'], 1], 'bongo_m': [[D + 'Bongos/BongoH_HitMuted1_v1_*'], [D + 'Bongos/BongoH_HitMuted1_v2_*'], .8],
    'conga_h': [[D + 'Conga/Quinto_HitN_v1_*'], [D + 'Conga/Quinto_HitN_v2_*'], [D + 'Conga/Quinto_HitN_v3_*'], 1.4], 'conga_l': [[D + 'Conga/Tumba_HitN_v1_*'], [D + 'Conga/Tumba_HitN_v2_*'], [D + 'Conga/Tumba_HitN_v3_*'], 1.8], 'conga_m': [[D + 'Conga/Conga_HitFM_v1_*'], [D + 'Conga/Conga_HitFM_v2_*'], .8],
    'tom_h': [[D + 'Tom 1/Mallet/TomH_HitM_v2_*'], [D + 'Tom 1/Mallet/TomH_HitM_v3_*'], [D + 'Tom 1/Mallet/TomH_HitM_v4_*'], 2.5], 'tom_l': [[D + 'Tom 2/Mallet/TomL_HitM_v2_*'], [D + 'Tom 2/Mallet/TomL_HitM_v3_*'], [D + 'Tom 2/Mallet/TomL_HitM_v4_*'], 3],
    'bass': [[D + 'Bass Drum 2/bassdrum_hit_pp*'], [D + 'Bass Drum 2/bassdrum_hit_mp*'], [D + 'Bass Drum 2/bassdrum_hit_mf*'], [D + 'Bass Drum 2/bassdrum_hit_f.*'], 4], 'bass_roll': [[D + 'Bass Drum 2/bassdrum_cresc_med*'], 6], 'kick': [[D + 'Bass Drum 1/BDrumNew_hit_v2_*'], [D + 'Bass Drum 1/BDrumNew_hit_v3_*'], [D + 'Bass Drum 1/BDrumNew_hit_v5_*'], 1.6],
    'snare': [[D + 'Snare Drum, Rope Tension/Low/RopeSnare_low_sn_Main_vl1_*'], [D + 'Snare Drum, Rope Tension/Low/RopeSnare_low_sn_Main_vl2_*'], [D + 'Snare Drum, Rope Tension/Low/RopeSnare_low_sn_Main_vl3_*'], 1.2], 'field': [[D + 'Snare Drum, Rope Tension/Low/RopeSnare_low_ns_Main_vl1_*'], [D + 'Snare Drum, Rope Tension/Low/RopeSnare_low_ns_Main_vl2_*'], [D + 'Snare Drum, Rope Tension/Low/RopeSnare_low_ns_Main_vl3_*'], 1.5],
    'shake_d': [[I + 'Shaker, Small/Mid_ShakerLowFaster_Down_*'], .5], 'shake_u': [[I + 'Shaker, Small/Mid_ShakerLowFaster_Up_*'], .5], 'shake_s': [[I + 'Shaker, Small/Mid_Shaker_Slap_*'], .5], 'seeds_d': [[I + 'Shaker, Large/LShaker_Shake1D_*'], .7], 'seeds_u': [[I + 'Shaker, Large/LShaker_Shake1U_*'], .7],
    'tamb': [[I + 'Tambourine 2/Tamb2_Hit_v1_*'], [I + 'Tambourine 2/Tamb2_Hit_v2_*'], 1.2], 'tamb_s': [[I + 'Tambourine 1/Tamb1_Shake_*'], .8], 'tamb_r': [[I + 'Tambourine 2/Tamb2_Roll_v1_*'], [I + 'Tambourine 2/Tamb2_Roll_v2_*'], 3], 'claves': [[I + 'Claves/Claves2_Hit_v1_*'], [I + 'Claves/Claves2_Hit_v2_*'], .8],
    'wood': [[I + 'Woodblock/wood_click_pp_*'], [I + 'Woodblock/wood_click_mp*'], [I + 'Woodblock/wood_click_f_*'], .8], 'wood_l': [[I + 'Woodblock/wood_click3_vl1*'], [I + 'Woodblock/wood_click3_vl2*'], .8], 'log_h': [[I + 'Slit Drum/LogDrumHi_MedM_v1_*'], [I + 'Slit Drum/LogDrumHi_MedM_v2_*'], [I + 'Slit Drum/LogDrumHi_MedM_v3_*'], 2], 'log_l': [[I + 'Slit Drum/LogDrumLo_MedM_v1_*'], [I + 'Slit Drum/LogDrumLo_MedM_v2_*'], [I + 'Slit Drum/LogDrumLo_MedM_v3_*'], 2],
    'tri': [[I + 'Triangles/Triangle3_Hit_v1_*'], [I + 'Triangles/Triangle3_Hit_v2_*'], 4], 'tri_m': [[I + 'Triangles/Triangle3_HitM_v1_*'], [I + 'Triangles/Triangle3_HitM_v2_*'], .6], 'fingers': [[I + 'Finger Cymbals/Fing_Cymb*'], 4], 'sleigh': [[I + 'Sleigh Bells/Sleighbells_Hit_*'], 1.2], 'cabasa': [[I + 'Cabasa/Cabasa1_Hit_*'], .6],
    'hat': [[I + 'Hi-Hat Cymbal/HiHat_HitC_v1_*'], [I + 'Hi-Hat Cymbal/HiHat_HitC_v2_*'], .5], 'hat_o': [[I + 'Hi-Hat Cymbal/HiHat_HitLoose_*'], 1.2], 'clap': [[I + 'Claps/Clap_rr*'], .8], 'anvil': [[I + 'Brake Drum/BrakeDrum1_Hammer_v1_*'], [I + 'Brake Drum/BrakeDrum1_Hammer_v2_*'], 2], 'bell': [[I + 'Hand Bells, Nepalese/HB_*'], 5],
    'cajon_l': [[I + 'Cajon/Cajon_hit1_mp_*'], [I + 'Cajon/Cajon_hit1_f_*'], 1], 'cajon_h': [[I + 'Cajon/Cajon_hit3_p_*'], [I + 'Cajon/Cajon_hit3_mp_*'], [I + 'Cajon/Cajon_hit3_f_*'], .8], 'rim': [[I + 'Cajon/Cajon_hit2_pp_*'], [I + 'Cajon/Cajon_hit2_mp_*'], .6],
    'cym': [[I + 'Suspended Cymbal 1/susCymb1_hit_pp*'], [I + 'Suspended Cymbal 1/susCymb1_hit_mp*'], [I + 'Suspended Cymbal 1/susCymb1_hit_f1*'], 7], 'swell2': [[I + 'Suspended Cymbal 1/susCymb1_cresc_2s*'], 7], 'swell4': [[I + 'Suspended Cymbal 1/susCymb1_cresc_4s*'], 9], 'ride': [[I + 'Suspended Cymbal 1/susCymb1_hit_stick_pp*'], [I + 'Suspended Cymbal 1/susCymb1_hit_stick_mp*'], 3],
    'gong': [[I + 'Gong 1/gong_p*'], [I + 'Gong 1/gong_mf*'], [I + 'Gong 1/gong_f.*'], 9], 'chime_up': [[I + 'Mark Trees/Legacy/windchimes_slowAsc*'], 5], 'chime_down': [[I + 'Mark Trees/Legacy/windchimes_slowDesc*'], 5], 'belltree': [[I + 'Bell Tree/Stroke/BellTree_Stroke_*'], 4], 'sea': [[C + 'Membranophones/Other Membranophones/Ocean Drum/OceanDrum_Sus_1*'], 9], 'guiro': [[I + 'Guiro/*'], 1],
}
def build_kit():
    keep = {}; names = []
    for n, v in KIT.items():
        for l, pats in enumerate(v[:-1]):
            ps = sorted(sum([glob.glob(q.replace('[', '[[]') if '*' not in q else q) for q in pats], [])); ps = [q for q in ps if q.endswith('.wav')]
            if not ps: print('nothing for', n, l, pats); continue
            for r, q in enumerate(ps[:4]):
                x = read(q); e = np.abs(x).max(axis=1); top = e.max(); swell = n.startswith('swell') or n.endswith('_roll') or n in ('sea', 'tamb_r', 'chime_up', 'chime_down'); on = int(np.argmax(e > top * (.01 if swell else .06))); x = x[max(0, on - int(.002 * SR)):][:int(v[-1] * SR)].copy()
                fo = min(len(x) // 2, int(.2 * SR)); x[-fo:] *= (np.linspace(1, 0, fo) ** 1.5)[:, None]; x *= np.float32(.5 / (np.sort(np.abs(x).max(axis=1))[-int(.004 * SR)] + 1e-9)); keep['%s|%d|%d' % (n, l, r)] = (np.clip(x, -1, 1) * 32767).round().astype(np.int16)
    np.savez(BANK + '/kit.npz', **keep); print('kit: %d drums, %d takes, %.0f MB' % (len(KIT), len(keep), sum(a.nbytes for a in keep.values()) / 1e6))
# tuned drums: five kettledrums, whose pitch is measured
def build_timpani():
    items = []
    for d in range(1, 6):
        for v, lay in (('v1', 0), ('v3', 1), ('v4', 2)):
            for q in sorted(glob.glob(P + 'Timpani/Timpani%d_Hit_%s_*' % (d, v))): items.append([d, lay, read(q)])
    f = {}
    for d in range(1, 6):
        x = np.concatenate([i[2][int(.05 * SR):int(.9 * SR)].mean(axis=1) for i in items if i[0] == d][:1]); n = 1 << 18; sp = np.abs(np.fft.rfft(x * np.hanning(len(x)), n)); lo, hi = int(60 * n / SR), int(240 * n / SR); f[d] = (lo + int(sp[lo:hi].argmax())) * SR / n
    out = []
    for d, lay, x in items:
        k = 69 + 12 * np.log2(f[d] / 440); e = np.abs(x).max(axis=1); on = int(np.argmax(e > e.max() * .05)); y = x[max(0, on - 90):][:int(3.5 * SR)].copy(); fo = int(.3 * SR); y[-fo:] *= (np.linspace(1, 0, fo) ** 1.5)[:, None]; y *= np.float32(.1 / loud(y, False)); out.append([int(round(k)), lay, y, (k - round(k)) * 100])
    data = np.concatenate([o[2] for o in out]); pk = np.abs(data).max(); np.savez(BANK + '/timpani.npz', keys=np.array([o[0] for o in out]), lays=np.array([o[1] for o in out]), cents=np.array([o[3] for o in out]), cut=np.cumsum([0] + [len(o[2]) for o in out]), gain=pk, held=False, data=(data / pk * 32767).round().astype(np.int16)); print('timpani', {d: round(69 + 12 * np.log2(v / 440), 2) for d, v in f.items()}, len(out))

def build(name):
    if name == 'kit': return build_kit()
    if name == 'timpani': return build_timpani()
    folder, must, held, layers, most, o = SETS[name]; items = []
    for p in sorted(glob.glob(glob.escape(folder) + '/*.wav') + glob.glob(glob.escape(folder) + '/*.flac')):
        b = os.path.basename(p).rsplit('.', 1)[0]; k = note_of(b if 'note' not in o else o['note'](b))
        if k is None or must not in b: continue
        lay = next((i for i, w in reversed(list(enumerate(layers))) if any(q in b for q in w.split('|'))), None)
        if lay is None: continue
        x = read(p); e = np.abs(x).max(axis=1); top = e.max()
        if top < 1e-4: continue
        on = int(np.argmax(e > top * (.02 if held else .05))); x = x[max(0, on - int(.004 * SR)):]; x = x[:int(most * SR)].copy()
        fi = min(len(x) // 2, int(.003 * SR)); x[:fi] *= np.linspace(0, 1, fi)[:, None]; fo = min(len(x) // 2, int((.6 if held else .25) * SR)); x[-fo:] *= (np.linspace(1, 0, fo) ** 1.5)[:, None]; items.append([k, lay, x, b])
    if not items: print(name, 'NOTHING'); return
    off = octave([(k, x) for k, _, x, _ in items]); ks = []; los = {}
    for it in items: it[0] += 12 * off; it.append(pitch(it[2], it[0])); it.append(loud(it[2], held))
    # one loudness for every note of a layer, with the instrument's own slope from low to high kept in a gentle line
    for lay in sorted(set(i[1] for i in items)):
        g = [i for i in items if i[1] == lay]; x = np.array([i[0] for i in g], float); y = np.log([i[5] for i in g]); a = np.polyfit(x - x.mean(), y, 1) if len(set(x)) > 2 else np.array([0, y.mean()]); a[0] = np.clip(a[0], -.02, .02)
        for i in g: i[2] = i[2] * np.float32(np.exp(a[0] * (i[0] - x.mean()) * .5) * .1 / i[5])
    keys = np.array([i[0] for i in items]); lays = np.array([i[1] for i in items]); cents = np.array([i[4] for i in items]); cut = np.cumsum([0] + [len(i[2]) for i in items]); pk = max(np.abs(i[2]).max() for i in items); data = np.concatenate([i[2] for i in items]) / pk
    os.makedirs(BANK, exist_ok=True); np.savez(BANK + '/%s.npz' % name, keys=keys, lays=lays, cents=cents, cut=cut, gain=pk, held=held, data=(data * 32767).round().astype(np.int16))
    print('%-15s %3d notes, %s to %s, octave %+d, layers %d, off by %.0f cents at most (%.0f on average), %.0f MB' % (name, len(items), keys.min(), keys.max(), off, lays.max() + 1, np.abs(cents).max(), np.abs(cents).mean(), data.nbytes / 2e6))

# ------------------------------------------------------------------ in tune from the first moment to the last, and there on time
BARS = {'marimba', 'vibes', 'vibes_bowed', 'glock', 'xylo', 'chimes', 'kalimba', 'kalimba_low', 'mbira', 'balafon'}      # struck bars and tongues: only their first partial says how high they are
BELLS = {'tubes'}                                                                                                     # a tubular bell is heard an octave under its fourth partial
GLIDE = {'tranh', 'guitar', 'strumstick', 'harp', 'concert_harp', 'bass_pizz', 'cellos_pizz', 'psaltery_pluck', 'kalimba', 'kalimba_low', 'mbira', 'piano'}      # a plucked string begins a little high
MANY = {'violins': .60, 'violas': .60, 'cellos': .60, 'violins_trem': .8, 'violas_trem': .8, 'cellos_trem': .8}       # a section: many pitches at once, so only its slow drift is taken out
def parts_of(name): return (1,) if name in BARS else (2,) if name in BELLS else (1, 2, 3, 4, 5)
def curve(m, f0, parts, hop=441):
    """The pitch every hundredth of a second, in cents from f0, and how loud it is."""
    n = int(np.clip(2 ** np.ceil(np.log2(7 * SR / f0)), 2048, 16384)); w = np.hanning(n); N = 4 * n; C = []; E = []; pad = np.concatenate([np.zeros(n // 2, np.float32), m, np.zeros(n, np.float32)])
    for i in range(0, len(m), hop):
        P = np.abs(np.fft.rfft(pad[i:i + n] * w, N)); num = den = e = 0.0
        for q in parts:
            f = f0 * q
            if f > 10000 or f < 30: continue
            a = max(2, int(f * 2 ** (-75 / 1200) * N / SR)); b = int(f * 2 ** (75 / 1200) * N / SR) + 2; j = a + int(np.argmax(P[a:b])); e += P[j]
            if a < j < b - 1: x, y, z = np.log(P[j - 1:j + 2] + 1e-12); o = .5 * (x - z) / (x - 2 * y + z + 1e-12); v = P[j] * q ** .5; num += v * 1200 * np.log2((j + np.clip(o, -1, 1)) * SR / N / f); den += v
        C.append(num / den if den > 0 else np.nan); E.append(e)
    return np.array(C), np.array(E)
@njit(cache=True)
def warp(x, r):
    """Played at a speed that changes: r for every sample."""
    n = x.shape[0]; out = np.zeros((int(n * 1.06) + 8, 2), np.float32); p = 0.0; i = 0
    while True:
        k = int(p)
        if k + 2 >= n or i >= out.shape[0]: break
        f = p - k; km = k - 1 if k > 0 else 0
        for c in range(2): a, b, d, q = x[km, c], x[k, c], x[k + 1, c], x[k + 2, c]; out[i, c] = b + .5 * f * (d - a + f * (2 * a - 5 * b + 4 * d - q + f * (3 * (b - d) + q - a)))
        p += r[k]; i += 1
    return out[:i]
def smooth(c, e, sec):
    """The slow part of a curve, louder moments counting for more (a vibrato goes round it and stays)."""
    n = max(3, int(sec * 100) | 1); k = np.hanning(n + 2)[1:-1]; w = np.where(np.isnan(c), 0, e); v = np.where(np.isnan(c), 0, c); return np.convolve(v * w, k, 'same') / np.maximum(np.convolve(w, k, 'same'), 1e-9)
def there(x, held):
    """When a note is there (s): where it first comes within 5 dB of what it has once it stands (held), or within 6 of its peak (struck)."""
    e = 10 * np.log10(uniform_filter1d((x.astype(np.float64) ** 2).mean(axis=1), int(.012 * SR)) + 1e-12)
    if not held: a = e[:int(.25 * SR)]; return float(np.argmax(a > a.max() - 6)) / SR
    st = np.median(e[int(.35 * SR):int(1.4 * SR)]) if len(e) > .8 * SR else e.max() - 3; k = np.flatnonzero(e[:int(.7 * SR)] > st - 5); return float(k[0]) / SR if len(k) else 0.0
def true(name):
    d = dict(np.load(BANK + '/%s.npz' % name)); keys, cents, cut, held = d['keys'], d['cents'].astype(float), d['cut'], bool(d['held']); out = []; on = []; was = []; parts = parts_of(name)
    for i in range(len(keys)):
        x = d['data'][cut[i]:cut[i + 1]].astype(np.float32); f0 = 440 * 2 ** ((keys[i] + cents[i] / 100 - 69) / 12); c, e = curve(x.mean(axis=1), f0, parts); ok = (e > e.max() * 10 ** -1.6) & ~np.isnan(c) & (np.abs(c) < 74)
        if ok.sum() > 3:
            body = np.zeros(len(c), bool); body[12 if held else 3:700 if held else 50] = True; use = ok & body if (ok & body).sum() > 3 else ok; q = c[use]; u = np.ones(len(q)) if held else e[use]; o = np.argsort(q); mid = float(q[o][np.searchsorted(np.cumsum(u[o]), u.sum() / 2)])
            drift = np.where(smooth(ok.astype(float), np.ones(len(ok)), .3) > .35, np.clip(smooth(np.where(ok, c, np.nan), e, MANY.get(name, .34 if held else .30)), -70, 70), mid) if held or name in GLIDE else np.full(len(c), mid)
            x = warp(x, np.interp(np.arange(len(x)), np.arange(len(c)) * 441, 2.0 ** (-drift / 1200)).astype(np.float64)); was.append(mid); c, e = curve(x.mean(axis=1), f0, parts); ok = (e > e.max() * 10 ** -1.5) & ~np.isnan(c); ok[:12 if held else 3] = False; ok[700 if held else 50:] = False
            if ok.sum() > 3: left = float(np.average(c[ok], weights=e[ok] if not held else None)); cents[i] += left if abs(left) < 25 else 0.0
        out.append(x); on.append(there(x / 32767, held))
    np.savez(BANK + '/%s.npz' % name, keys=keys, lays=d['lays'], cents=cents, cut=np.cumsum([0] + [len(x) for x in out]), gain=d['gain'], held=held, on=np.array(on), data=np.clip(np.concatenate(out).round(), -32767, 32767).astype(np.int16)); print('%-15s brought into tune: it was off by %.0f cents at most; there after %.0f ms, %.0f at most' % (name, np.abs(was).max(), np.mean(on) * 1000, np.max(on) * 1000))

if __name__ == '__main__':
    for n in sys.argv[1:] or list(SETS) + ['kit', 'timpani']:
        if sys.argv[1:] or n not in SETS or os.path.isdir(SETS[n][0]):
            build(n)
            if n in SETS: true(n)
