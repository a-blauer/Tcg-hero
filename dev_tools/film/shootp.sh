#!/bin/bash
# films scenes: [R=1920x1080|640x360] SCENES=a,b bash /tmp/shoot.sh script.gd name [home]   -> /tmp/film/<name>.avi and <name>.log
mkdir -p /tmp/film /tmp/film/$2; export GD_FIRST=1; H=${3:-/tmp/film_home}; mkdir -p $H; R=${R:-1920x1080}; RW=${R%x*}; RH=${R#*x}
C=/home/claude/tcg-chk; cd $C; printf '[display]\nwindow/size/window_width_override=%s\nwindow/size/window_height_override=%s\n' $RW $RH > $C/override.cfg
python3 - "$H" $RW $RH <<'P'
import json,os,sys
for d in ('TCG Hero','TCG Hero Dig Test'):
    p=os.path.join(sys.argv[1],'godot/app_userdata',d); os.makedirs(p,exist_ok=True); f=p+'/settings.json'; s=json.load(open(f)) if os.path.exists(f) else {}
    s['res']=[int(sys.argv[2]),int(sys.argv[3])]; s['music']=0.0; s['amb']=0.5; s['mode']=0; json.dump(s,open(f,'w'))
P
XDG_DATA_HOME=$H GD_TIMEOUT=${T:-1700} timeout $((${T:-1700}+900)) xvfb-run -a -s "-screen 0 1920x1080x24" /home/claude/tools/gd --write-movie /tmp/film/$2/f.png --fixed-fps 30 --path . -- --peek --only=ext --file=$1 > /tmp/film/$2.log 2>&1
grep -a "HARV\|SCRIPT ERROR\|Invalid\|Parse\|   at: .*gd" /tmp/film/$2.log | grep -v "HARV done" | cut -c1-${C2:-240} | head -${N:-70}; ls /tmp/film/$2 | wc -l
