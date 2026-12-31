# Plays an exported build with a real pointer and real keys, on a display of its own. What a script in the game calls straight cannot be missed by a player; this can.
#   Xvfb :77 -screen 0 1280x720x24 & DISPLAY=:77 XDG_DATA_HOME=/tmp/playhome build/linux/<game> --audio-driver Dummy &
#   DISPLAY=:77 python3 dev_tools/hands.py "move 218 330" "wait 0.8" "click" "wait 2" "shot title"      (pictures go to /tmp/fx/play)
# Give the pointer most of a second between moving and clicking: without a graphics card a button needs a few pictures to notice it. Two of them, :77 and :78, play together.
# "key h" "down w" "up w" "hold d 1.2" "move 640 360" "click [left|right]" "press left" "rel left" "drag x y x2 y2 secs" "type words" "wait 0.5" "shot name" "wheel -3"
import sys, time, subprocess, os
from Xlib import X, XK, display
from Xlib.ext import xtest
d = display.Display(os.environ.get('DISPLAY', ':77'))
NAMES = {'esc': 'Escape', 'enter': 'Return', 'space': 'space', 'shift': 'Shift_L', 'tab': 'Tab', 'ctrl': 'Control_L', 'up_': 'Up', 'down_': 'Down', 'back': 'BackSpace', 'del': 'Delete'}
def code(k): return d.keysym_to_keycode(XK.string_to_keysym(NAMES.get(k, k)))
def ev(kind, c, x=0, y=0): xtest.fake_input(d, kind, c, x=x, y=y); d.sync()
B = {'left': 1, 'middle': 2, 'right': 3}
for a in sys.argv[1:]:
    w = a.split(); c = w[0]
    if c == 'key': ev(X.KeyPress, code(w[1])); time.sleep(0.2); ev(X.KeyRelease, code(w[1])); time.sleep(0.12)
    elif c == 'down': ev(X.KeyPress, code(w[1]))
    elif c == 'up': ev(X.KeyRelease, code(w[1]))
    elif c == 'hold': ev(X.KeyPress, code(w[1])); time.sleep(float(w[2])); ev(X.KeyRelease, code(w[1])); time.sleep(0.05)
    elif c == 'move': ev(X.MotionNotify, 0, int(w[1]), int(w[2])); time.sleep(0.08)
    elif c == 'click': b = B[w[1]] if len(w) > 1 else 1; ev(X.ButtonPress, b); time.sleep(0.25); ev(X.ButtonRelease, b); time.sleep(0.15)
    elif c == 'at': ev(X.MotionNotify, 0, int(w[1]), int(w[2])); time.sleep(0.3); ev(X.ButtonPress, 1); time.sleep(0.25); ev(X.ButtonRelease, 1); time.sleep(0.2)
    elif c == 'press': ev(X.ButtonPress, B[w[1]])
    elif c == 'rel': ev(X.ButtonRelease, B[w[1]])
    elif c == 'wheel':
        n = int(w[1]); b = 4 if n > 0 else 5
        for _ in range(abs(n)): ev(X.ButtonPress, b); ev(X.ButtonRelease, b); time.sleep(0.05)
    elif c == 'type':
        for ch in a[5:]:
            k = d.keysym_to_keycode(XK.string_to_keysym({' ': 'space', '-': 'minus'}.get(ch, ch))); up = ch.isupper()
            if up: ev(X.KeyPress, code('shift'))
            ev(X.KeyPress, k); time.sleep(0.03); ev(X.KeyRelease, k)
            if up: ev(X.KeyRelease, code('shift'))
            time.sleep(0.04)
    elif c == 'wait': time.sleep(float(w[1]))
    elif c == 'shot': subprocess.run(['import', '-window', 'root', '-silent', '/tmp/fx/play/%s.png' % w[1]], env=dict(os.environ))
