#!/bin/bash
# Quick parse check of the game and its tests: start the test harness with no groups, and stop it as soon as it reports a parse error or finishes.
# A parse error otherwise makes a test run hang until its timeout. Set GODOT to the Godot command (default: godot).
cd "$(dirname "$0")/.."
G=${GODOT:-godot}; log=$(mktemp); home=$(mktemp -d)
XDG_DATA_HOME=$home setsid timeout 260 xvfb-run -a -s "-screen 0 1280x720x24" $G --path . -- --smoke --tail --just=_no_such_group > $log 2>&1 &
pid=$!
for i in $(seq 1 250); do
  sleep 1
  if grep -qE "Parse Error|Compile Error|SMOKE DONE" $log; then break; fi
  if ! kill -0 $pid 2>/dev/null; then break; fi
done
grep -E "Parse Error|Compile Error|SMOKE DONE" -A1 $log | head -6
kill -TERM -- -$pid 2>/dev/null; sleep 1; kill -KILL -- -$pid 2>/dev/null      # the whole run, Godot included, whether or not it quit by itself
if grep -qE "Parse Error|Compile Error" $log; then echo "PARSE FAILED"; exit 1; fi
exit 0
