# the film copy only: whatever moves by the computer's own clock goes by the film's (thirty pictures a second), or it races when a picture takes half a second to draw
import re,glob,os
R='/home/claude/tcg-chk/'; n=0
open(R+'src/reel.gd','w').write('class_name Reel\nextends RefCounted\n## The film\'s clock: a thirtieth of a second for every picture.\nstatic func ms() -> int: return int(Engine.get_process_frames() * 1000.0 / 30.0)\nstatic func usec() -> int: return ms() * 1000\n')
for f in glob.glob(R+'src/*.gd'):
    if os.path.basename(f) in ('net.gd','net_meet.gd','net_link.gd','reel.gd'): continue
    s=open(f).read(); t=s.replace('Time.get_ticks_msec()','Reel.ms()')
    if t!=s: open(f,'w').write(t); n+=1
print(n,'files go by the film clock')
