#!/bin/bash
# 1.23.0: films a script of peek's with its sound, 30 pictures a second (Godot's Movie Maker).
#   dev_tools/film_sound.sh <script.gd> <out.avi> [seconds it may take, 560]
# The script is one for --peek --only=ext (extends RefCounted, func run(pk): ..., and it must end with pk.get_tree().quit()). Uncompressed: about 4 MB a second.
G=${GODOT:-godot}; cd "$(dirname "$0")/.."
XDG_DATA_HOME=${XDG_DATA_HOME:-/tmp/film_home} timeout "${3:-560}" xvfb-run -a -s "-screen 0 1280x720x24" $G --write-movie "$2" --fixed-fps 30 --path . -- --peek --only=ext --file="$1"
