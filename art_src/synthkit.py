"""A small studio: real sampled instruments (a General MIDI SoundFont) played from Python, a room reverb, and a limiter.
Songs are written as chords and scale degrees, so the same tune can be recast in any key or mode."""
import numpy as np, random, subprocess, wave, os
import tinysoundfont
from scipy.signal import fftconvolve, butter, sosfilt
SR = 44100
SF2 = os.environ.get('TCG_SF2', '/home/claude/sf/GeneralUser-GS/GeneralUser-GS.sf2')
MODES = dict(major=[0, 2, 4, 5, 7, 9, 11], minor=[0, 2, 3, 5, 7, 8, 10], dorian=[0, 2, 3, 5, 7, 9, 10], lydian=[0, 2, 4, 6, 7, 9, 11],
             phrygian=[0, 1, 4, 5, 7, 8, 10], mixo=[0, 2, 4, 5, 7, 9, 10])
KICK, RIM, SNARE, HAT, OHAT, TOM_L, TOM_H, TAMB, SHAKER, CLAVE, WOOD_H, WOOD_L, TRI, CONGA_H, CONGA_L, BONGO_H, BONGO_L, CRASH = 36, 37, 38, 42, 46, 45, 50, 54, 69, 75, 76, 77, 81, 62, 64, 60, 61, 49

class Song:
    def __init__(s, bpm, bars, root=60, mode='major', beats=4, seed=1, swing=0.0):
        s.bpm, s.bars, s.root, s.mode, s.beats = bpm, bars, root, MODES[mode], beats
        s.ev = []; s.inst = {}; s.rnd = random.Random(seed); s.swing = swing
    def spb(s): return 60.0 / s.bpm
    def length(s): return int(round(s.bars * s.beats * s.spb() * SR))
    def voice(s, ch, preset, vol=100, pan=64, drums=False): s.inst[ch] = (preset, vol, pan, drums)
    def p(s, d, octave=0):
        """Scale degree (0 is the tonic, 7 the tonic an octave up) to a MIDI key."""
        return s.root + 12 * (d // 7 + octave) + s.mode[d % 7]
    def chord(s, d, n=3, octave=0): return [s.p(d + 2 * i, octave) for i in range(n)]
    def note(s, ch, beat, dur, key, vel=90, human=True):
        if s.swing and abs((beat * 2) % 2 - 1.0) < 1e-6: beat += s.swing            # push the off-beat eighths late
        t = beat * s.spb(); d = dur * s.spb()
        if human: t += s.rnd.uniform(-0.006, 0.008); vel = int(max(1, min(127, vel + s.rnd.randint(-7, 7))))
        s.ev.append((max(0.0, t), 1, ch, key, vel)); s.ev.append((max(0.0, t) + max(0.03, d), 0, ch, key, 0))
    def line(s, ch, start, notes, octave=0, vel=92, legato=0.92):
        """A melody as (scale degree or None for a rest, beats)."""
        b = start
        for d, dur in notes:
            if d is not None: s.note(ch, b, dur * legato, s.p(d, octave), vel + (6 if abs(b % s.beats) < 1e-6 else 0))
            b += dur
        return b
    def drums(s, ch, bar, pattern, vel=80, steps=8):
        """pattern: {key: 'x...x...'} over one bar; x hit, X accent, - quiet."""
        for key, pat in pattern.items():
            n = len(pat)
            for i, c in enumerate(pat):
                if c in 'xX-': s.note(ch, bar * s.beats + i * s.beats / n, 0.2, key, vel + (22 if c == 'X' else (-26 if c == '-' else 0)))
    def render(s, wet=0.2, room=1.5, gain=1.0):
        syn = tinysoundfont.Synth(samplerate=SR); sf = syn.sfload(SF2)
        for ch, (preset, vol, pan, dr) in s.inst.items():
            syn.program_select(ch, sf, 128 if dr else 0, preset, dr); syn.control_change(ch, 7, vol); syn.control_change(ch, 10, pan)
        L = s.length(); L_s = L / SR
        ev = sorted([(t % L_s if st else t, st, ch, k, v) for (t, st, ch, k, v) in s.ev if True], key=lambda e: (e[0], e[1]))
        ev = [(t, st, ch, k, v) for (t, st, ch, k, v) in s.ev]                       # note-offs past the end ring into the next pass
        both = sorted(ev + [(t + L_s, st, ch, k, v) for (t, st, ch, k, v) in ev], key=lambda e: (e[0], e[1]))
        out = []; pos = 0
        for t, st, ch, k, v in both:
            at = int(t * SR)
            if at >= 2 * L: break
            if at > pos: out.append(np.frombuffer(bytes(syn.generate(at - pos)), dtype=np.float32).reshape(-1, 2).copy()); pos = at
            if st: syn.noteon(ch, k, v)
            else: syn.noteoff(ch, k)
        if pos < 2 * L: out.append(np.frombuffer(bytes(syn.generate(2 * L - pos)), dtype=np.float32).reshape(-1, 2).copy())
        x = np.concatenate(out)[L:2 * L].astype(np.float64)                         # the second pass: the first one's tails are already ringing in it
        return master(reverb(x, wet, room, loop=True), gain)

def reverb(x, wet=0.2, room=1.5, loop=False, seed=3):
    """A room: decaying noise, darker as it fades. With loop=True the tail wraps round, so a looped track has no seam."""
    if wet <= 0: return x
    rs = np.random.RandomState(seed); n = int(SR * room); t = np.arange(n) / SR
    ir = rs.randn(n, 2) * np.exp(-t * 6.9 / room)[:, None]; ir[:int(SR * 0.012)] = 0
    sos = butter(2, [300, 5200], btype='band', fs=SR, output='sos'); ir = sosfilt(sos, ir, axis=0); ir /= np.sqrt((ir ** 2).sum(axis=0))[None, :] + 1e-9
    if x.ndim == 1: x = np.stack([x, x], axis=1)
    y = np.zeros_like(x)
    for c in range(2):
        if loop:
            N = len(x); k = np.zeros(N); m = min(N, n); k[:m] = ir[:m, c]; y[:, c] = np.real(np.fft.ifft(np.fft.fft(x[:, c]) * np.fft.fft(k)))
        else: y[:, c] = fftconvolve(x[:, c], ir[:, c])[:len(x)]
    return x + y * wet * 0.9

def master(x, gain=1.0, target=0.25):
    """Bring the track to a steady loudness, then round off the peaks instead of clipping them."""
    rms = np.sqrt((x ** 2).mean()) + 1e-9; x = x * (target / rms) * gain
    return np.tanh(x * 1.15) * 0.95

def save_ogg(path, x, q=4):
    x = np.clip(x, -1, 1); w = wave.open('/tmp/_m.wav', 'wb'); w.setnchannels(x.shape[1] if x.ndim > 1 else 1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/_m.wav', '-c:a', 'libvorbis', '-q:a', str(q), path], check=True)

def save_wav(path, x, vol=0.85, sr=SR):
    x = np.asarray(x, dtype=np.float64)
    if x.ndim > 1: x = x.mean(axis=1)
    x = x / (np.abs(x).max() + 1e-9) * vol; w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()

def oneshot(preset, keys, dur, vel=100, drums=False, tail=0.6, gap=0.0):
    """Play one or more notes on one instrument and return the sound (mono). keys: [(key, start seconds, length seconds, velocity)]."""
    syn = tinysoundfont.Synth(samplerate=SR); sf = syn.sfload(SF2); syn.program_select(0, sf, 128 if drums else 0, preset, drums)
    ev = []
    for k in keys:
        key, t0, ln = k[0], k[1], k[2]; v = k[3] if len(k) > 3 else vel
        ev.append((t0, 1, key, v)); ev.append((t0 + ln, 0, key, 0))
    ev.sort(); out = []; pos = 0; total = int((dur + tail) * SR)
    for t, st, key, v in ev:
        at = min(total, int(t * SR))
        if at > pos: out.append(np.frombuffer(bytes(syn.generate(at - pos)), dtype=np.float32).reshape(-1, 2).copy()); pos = at
        if st: syn.noteon(0, key, v)
        else: syn.noteoff(0, key)
    if pos < total: out.append(np.frombuffer(bytes(syn.generate(total - pos)), dtype=np.float32).reshape(-1, 2).copy())
    return np.concatenate(out).mean(axis=1).astype(np.float64)
