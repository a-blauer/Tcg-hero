#!/bin/bash
# the film's copy of the game, brought up to date and ready to be filmed: bash prep.sh   (always run this before a take; without the import the copy does not know its own classes, and a take records nothing for as long as it is let)
python3 /tmp/sync.py /home/claude/tcg-dig /home/claude/tcg-chk | head -1; python3 /tmp/w/film2/reelclock.py; cd /home/claude/tcg-chk
XDG_DATA_HOME=/tmp/film_home GD_TIMEOUT=900 /home/claude/tools/gd --headless --path . --import > /tmp/film/import.log 2>&1
XDG_DATA_HOME=/tmp/film_home GD_TIMEOUT=300 /home/claude/tools/gd --headless --quit-after 40 --path . -- --peek --only=none > /tmp/film/check.log 2>&1
if grep -aq "Parse Error\|Failed to load script" /tmp/film/check.log; then echo "NOT READY"; grep -a "Parse Error" /tmp/film/check.log | head -5; exit 1; fi; echo ready
