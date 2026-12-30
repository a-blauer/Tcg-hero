"""the thirteen made again: every version of each, for the board. writes site/audio/pick-<name>.wav (or -A.mp3 ...) and site/picks.json"""
import sys,os,json; F='/home/claude/tcg-dig/art_src/foley'; os.chdir(F); sys.path.insert(0,F)
import numpy as np, subprocess, render, mix, set_again as A, amb; from kit import kloud, SR, N
OUT='/tmp/snd/site/'; os.makedirs(OUT+'audio',exist_ok=True); L=[]
ROWS=[('level_up','Level up','trophy',"Doesn't feel triumphant or exciting"),('reward','Reward','quest','Just bad overall'),('confirm','Confirmed','check','Not satisfying, too deep'),('coin','Coins','gold','Too heavy and thick'),('pickup','Picking something up','bag',''),('chest','Opening a chest','chest',''),('pack_tear','Opening a pack','pack','Too deep'),('c_hurt','Creature is hit','hit','Too clicky'),('burst','Magic bursts','burst','Kind of wet'),('ray','Beam','ray','Too harsh'),('blink','Blink',"blink","Doesn't sound like magic"),('cave_in','A wall falls in','cave',''),('amb_cave','Caves (background)','cave','The clacking sound')]
gap=np.zeros(int(.03*SR))
for k,n,p,said in ROWS:
    o=[]
    if k!='amb_cave':
        buf=[]; at=0
        for l,(says,fn,t) in sorted(A.OPT[k].items()):
            xs=render.takes(k,(fn,t)); T=[]
            for x in xs: T.append([round(at/SR,4),round(len(x)/SR,4)]); buf+=[x,gap]; at+=len(x)+len(gap)
            o.append({'l':l,'says':says,'t':T,'g':round(mix.LEVEL[k]-kloud(xs[0]),1)})
        render.write(OUT+'audio/pick-%s.wav'%k,np.concatenate(buf))
    else:
        for l,(says,fn) in sorted(amb.CAVES.items()):
            amb.CAVE=l; x=amb.make('amb_cave').T; d=round(len(x)/SR,4); y=np.concatenate([x,x[:SR//2]]); dst=OUT+'audio/pick-amb_cave-%s.mp3'%l; subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar','44100','-i','-','-c:a','libmp3lame','-b:a','128k',dst],input=y.astype('<f4').tobytes(),check=True); o.append({'l':l,'says':says,'loop':d,'g':round(mix.AMB[k]-mix.long(dst),1)})
    L.append({'k':k,'n':n,'said':said,'now':(A.PICK.get(k) or amb.CAVE) if k!='amb_cave' else 'A','o':o}); print(k,[(q['l'],q['g']) for q in o])
json.dump(L,open(OUT+'picks.json','w'),separators=(',',':'))
