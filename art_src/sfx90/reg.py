"""The list of sounds: each recipe registers its name and how many takes to render."""
REG = {}
LIMIT = {}
def snd(name, takes=1, limit=0.0):
    """limit: dB of peak limiting for a sound whose first click would otherwise stick far out above its body."""
    def wrap(fn):
        REG[name] = (fn, takes); LIMIT[name] = limit; return fn
    return wrap
