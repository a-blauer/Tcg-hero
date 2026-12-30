"""The list of sounds: @snd(name, takes) over a recipe fn(r, k) (r: its own dice, k: which take). What kind of sound it is and how loud it is heard stand in mix.py, all together."""
REG = {}
def snd(name, takes=1):
    def f(fn): REG[name] = (fn, takes); return fn
    return f
