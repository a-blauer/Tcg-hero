# 0.90.0: superseded. Every effect is now made from scratch by art_src/sfx90/render.py; running this file would put the old sounds back.
"""The short sounds a piece of hand work ends on: one struck note each, no tune. Plain synthesis, no soundfont.
Run from art_src: python3 gen_work_notes.py  ->  ../assets/audio/work_great.wav, work_good.wav, work_rough.wav, pour.wav"""
import numpy as np, wave
SR = 44100
def t(d): return np.arange(int(SR * d)) / SR
def save(name, x, vol=0.8):
    x = x / max(1e-9, np.abs(x).max()) * vol; n = int(SR * 0.012); x[-n:] *= np.linspace(1, 0, n); x[:64] *= np.linspace(0, 1, 64)
    w = wave.open('../assets/audio/%s.wav' % name, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes()); w.close()
def bell(f, d, parts, decay):
    x = np.zeros(int(SR * d)); tt = t(d)
    for mult, amp, k in parts: x += amp * np.sin(2 * np.pi * f * mult * tt) * np.exp(-tt * decay * k)
    return x
# great work: one clear bell note, with a soft octave under it
save('work_great', bell(1046.5, 0.6, [(1, 1.0, 1.0), (2.0, 0.35, 1.6), (3.01, 0.18, 2.4), (0.5, 0.3, 0.8), (5.4, 0.06, 4.0)], 7.0), 0.7)
# good work: a rounder, lower note off a wooden bar
save('work_good', bell(784.0, 0.42, [(1, 1.0, 1.0), (3.9, 0.22, 3.0), (0.5, 0.25, 1.0), (9.2, 0.05, 6.0)], 10.0), 0.6)
# rough work: a dull knock
tt = t(0.24); rs = np.random.RandomState(7)
save('work_rough', np.sin(2 * np.pi * (196 - 60 * tt) * tt) * np.exp(-tt * 22) + 0.25 * rs.uniform(-1, 1, tt.size) * np.exp(-tt * 90), 0.6)
# something poured: a short rush with a glug under it
tt = t(0.42); nz = rs.uniform(-1, 1, tt.size); k = 24; nz = np.convolve(nz, np.ones(k) / k, 'same'); env = np.minimum(1, tt / 0.04) * np.exp(-tt * 6)
save('pour', nz * env * 1.6 + 0.5 * np.sin(2 * np.pi * np.cumsum(330 - 260 * tt / 0.42) / SR) * np.exp(-tt * 9) * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * tt)), 0.55)
print('wrote work_great, work_good, work_rough, pour')
