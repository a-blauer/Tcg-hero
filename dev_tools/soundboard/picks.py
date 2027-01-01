"""what is still to pick, what was made again and is in the game (with the other versions), and the eleven he chose. writes site/audio/pick-<name>.wav (or -A.mp3) and site/picks.json"""
import sys,os,json; F=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','art_src','foley')); os.chdir(F); sys.path.insert(0,F)
import numpy as np, subprocess, render, mix, set_again as A, amb; from kit import kloud, SR, N
OUT='/tmp/snd/site/'; os.makedirs(OUT+'audio',exist_ok=True); L=[]
NEW='2026-12-31T20:30:00Z'; TWO='2026-12-31T06:30:00Z'      # since when: a mark from before says nothing about the new ones
NEW213='2026-12-31T22:20:00Z'
TODO=[]
MORE=[('pour','Pouring','Sounds too much like scraping or grinding','ABC',TWO),('beat_perfect','Perfect step','Doesnt sound positive enough either','ABC',TWO),('work_good','Good piece','Dont sound positive enough','ABC',TWO),('work_great','Great piece','Dont sound positive enough','ABC',TWO)]
DONE=[('learn','Card learned: Common'),('learn_fine','Card learned: Uncommon or Rare'),('learn_grand','Card learned: Epic or Mythic'),('level_up','Level up'),('checkout','Customer ready to pay'),('c_hurt','Creature is hit'),('cave_in','A wall falls in'),('chest','Opening a chest'),('pickup','Picking something up'),('coin','Coins'),('confirm','Confirmed'),('pack_tear','Opening a pack'),('reward','Reward'),('burst','Magic bursts'),('ray','A beam'),('blink','Blink'),('amb_cave','The caves')]
gap=np.zeros(int(.03*SR))
def one(k,letters):
    buf=[]; at=0; o=[]
    for l in letters:
        says,fn,t=A.OPT[k][l]; xs=render.takes(k,(fn,t)); T=[]
        for x in xs: T.append([round(at/SR,4),round(len(x)/SR,4)]); buf+=[x,gap]; at+=len(x)+len(gap)
        o.append({'l':l,'says':says,'t':T,'g':round(mix.LEVEL[k]-kloud(xs[0]),1)})
    render.write(OUT+'audio/pick-%s.wav'%k,np.concatenate(buf)); return o
for k,n,said,ls,since in TODO+MORE: L.append({'k':k,'n':n,'said':said,'now':A.PICK[k],'o':one(k,ls),**({'since':since} if since else {}),**({'more':1} if (k,n,said,ls,since) in MORE else {})}); print(k,[(q['l'],q['g'],len(q['t'])) for q in L[-1]['o']])
for k,n in DONE:
    if k!='amb_cave': L.append({'k':k,'n':n,'done':1,'now':A.PICK[k],'o':one(k,A.PICK[k]),**({'since':NEW213 if k in ['learn','learn_fine','learn_grand','level_up'] else NEW} if k in ['checkout','c_hurt','learn','learn_fine','learn_grand','level_up'] else {})}); print(k,L[-1]['o'][0]['says']); continue
    l=amb.CAVE; says,fn=amb.CAVES[l]; x=amb.make('amb_cave').T; d=round(len(x)/SR,4); y=np.concatenate([x,x[:SR//2]])
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar','44100','-i','-','-c:a','libmp3lame','-b:a','128k',OUT+'audio/pick-amb_cave-%s.mp3'%l],input=y.astype('<f4').tobytes(),check=True)
    old=[r for r in json.load(open('/tmp/snd/picks_was.json')) if r['k']=='amb_cave'][0]; q=[z for z in old['o'] if z['l']==l][0]; L.append({'k':k,'n':n,'done':1,'now':l,'o':[q]}); print(k,q)
json.dump(L,open(OUT+'picks.json','w'),separators=(',',':'))
