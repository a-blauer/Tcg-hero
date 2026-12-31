#!/bin/bash
# Films moments of the game with Godot's Movie Maker (30 pictures a second, with the game's sounds):
#   SCENES=stairs,doors bash dev_tools/film.sh feel /tmp/film/x      -> /tmp/film/x.avi and x.log (scenes of dev_tools/feel.gd; "film" for those of film.gd)
# Where each scene begins and ends is in the log ("HARV CUT stairs in 69"). Then:
#   python3 dev_tools/flick.py /tmp/film/x.avi 69 130                 -> single pictures that differ from both their neighbors, and jumps in brightness
D="$(cd "$(dirname "$0")/.." && pwd)"; mkdir -p "$(dirname "$2")"
XDG_DATA_HOME=/tmp/film_home timeout 900 xvfb-run -a -s "-screen 0 1280x720x24" ${GODOT:-godot} --write-movie "$2.avi" --fixed-fps 30 --path "$D" -- --peek --only=ext --file="$D/dev_tools/$1.gd" > "$2.log" 2>&1
grep -a "HARV\|SCRIPT ERROR\|Parse" "$2.log" | cut -c1-240
