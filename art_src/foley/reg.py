"""The list of sounds: @snd(name, takes, level) over a recipe fn(r, k) (r: its own dice, k: which take). level is how loud it is in the game (data/audio_mix.json);
trim makes the file itself quieter, for what is hardly to be heard (the gain in the mix must stay between -14 and +12 dB, which is checked)."""
REG = {}; TRIM = {}
def snd(name, takes=1, level=-20.0, trim=0.0):
    def f(fn): REG[name] = (fn, takes, level); TRIM[name] = trim; return fn
    return f
