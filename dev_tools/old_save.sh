#!/bin/bash
# 1.25.1: makes a real save with an older version of the game, for tests/old_saves and dev_tools/old_saves.gd: a shop with a dozen stations, a case and some
# decorations. usage: dev_tools/old_save.sh <commit, or a project .zip> <file.json>      (GODOT: the Godot command)
# It unpacks that version beside this one, puts old_save_maker.gd into it as an autoload, imports it, and lets it start a shop, build, save and stop.
set -e
src=$1; out=$(realpath -m "$2"); here=$(cd "$(dirname "$0")/.." && pwd); G=${GODOT:-godot}; P=$(mktemp -d /tmp/old_game_XXXX)
if [ -f "$src" ]; then unzip -q "$src" -d "$P/zip" -x '*/art_src/*' '*/attic/*'; P=$(dirname "$(find "$P/zip" -name project.godot | head -1)"); else (cd "$here" && git archive "$src") | tar -x -C "$P" --exclude=art_src --exclude=docs; fi
[ -d "$here/.godot" ] && cp -r "$here/.godot" "$P/.godot" && rm -f "$P/.godot/global_script_class_cache.cfg" "$P/.godot/uid_cache.bin"      # most pictures are the same: importing takes seconds
cp "$here/dev_tools/old_save_maker.gd" "$P/zz_make.gd"
python3 - "$P/project.godot" <<'PY'
import sys
p = sys.argv[1]; s = open(p).read(); line = 'Zz="*res://zz_make.gd"\n'
i = s.find('[autoload]')
if i < 0: s += '\n[autoload]\n\n' + line
else:
    j = s.find('\n[', i + 5); j = len(s) if j < 0 else j; s = s[:j].rstrip('\n') + '\n' + line + '\n' + s[j + 1:]
open(p, 'w').write(s)
PY
export XDG_DATA_HOME="$P/data_home"; mkdir -p "$XDG_DATA_HOME"
timeout 900 $G --headless --path "$P" --import > "$P/import.log" 2>&1 || true
timeout 300 $G --headless --path "$P" > "$P/make.log" 2>&1 || true
grep -a "^ZZ\|Parse Error\|SCRIPT ERROR" "$P/make.log" | head -5 | cut -c1-300
cp "$(find "$XDG_DATA_HOME" -name save_1.json | head -1)" "$out" && echo "wrote $out (the old version is in $P: it can go)"
