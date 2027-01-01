"""The sound board (an artifact, "TCG Hero sound board"): packs every sound, as it is now and as it was in the last release, with a picture for each, into OUT.
    python3 build.py      then publish index.html, sounds.json, pictures.png, city.png and audio/ (new-*.wav, new-*.mp3 and music_*.mp3 first, old-* in a second call: 64 MB a call)
list.py names every sound in plain words. The player's marks are in the artifact's database: marks/<name>, settings/balance."""
import sys,os,json,re,subprocess,wave,math,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from list import S,AMB,MUS; import glob
from PIL import Image
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')); NEW=ROOT+'/assets/audio/'; OUT='/tmp/snd/site/'; OLD='/tmp/snd/old/'
os.makedirs(OUT+'audio',exist_ok=True); os.makedirs(OLD,exist_ok=True)
# "Before" is 1.29.0 (OLD holds its sounds, and mixdig.json how loud they were), but for what was made again since: the release that had the last one he did not like
WAS={'checkout':'fb0e236','pour':'8170acf','beat_perfect':'8170acf','work_good':'8170acf','work_great':'8170acf','tame_ok':'8170acf'}
def git(*a): return subprocess.run(['git','-C',ROOT]+list(a),capture_output=True,check=True).stdout
MO=json.load(open(OLD+'mixdig.json'))
for k,rev in WAS.items():
    mix=json.loads(git('show',rev+':data/audio_mix.json')); MO['sfx'][k]=mix['sfx'][k]; names=[f for f in git('ls-tree','--name-only',rev,'assets/audio/').decode().split('\n') if re.fullmatch(re.escape(k)+r'(_\d+)?\.wav',os.path.basename(f))]
    for f in names: open(OLD+os.path.basename(f),'wb').write(git('show',rev+':'+f))
    i=len(names)+1
    while os.path.exists(OLD+'%s_%d.wav'%(k,i)): os.remove(OLD+'%s_%d.wav'%(k,i)); i+=1
MN=json.load(open(ROOT+'/data/audio_mix.json')); ASK=MN['ask']
def rd(p): w=wave.open(p); assert w.getframerate()==44100 and w.getnchannels()==1; return np.frombuffer(w.readframes(w.getnframes()),'<i2')
def db(x): return 20*math.log10(x)
def pack(sec,names,d,M,tag):
    buf=[]; at=0; ix={}; gap=np.zeros(int(.03*44100),'<i2')
    for k in names:
        ps=[d+k+'.wav']; i=2
        while os.path.exists(d+'%s_%d.wav'%(k,i)): ps.append(d+'%s_%d.wav'%(k,i)); i+=1
        if not os.path.exists(ps[0]) or k not in M['sfx']: continue
        t=[]
        for p in ps: x=rd(p); t.append([round(at/44100,4),round(len(x)/44100,4)]); buf+=[x,gap]; at+=len(x)+len(gap)
        ix[k]={'t':t,'g':round(M['sfx'][k]+db(ASK[k]),1)}
    if not buf: return ix
    a=np.concatenate(buf); w=wave.open(OUT+'audio/%s-%s.wav'%(tag,sec),'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes(a.astype('<i2').tobytes()); w.close(); return ix
def heap(k,parts):
    """What was heard before where several sounds were played at once: them laid over one another, as loud as the game had them. parts: [(sound, at what volume), ...]."""
    L=[]
    for n,v in parts: L.append(rd(NEW+n+'.wav').astype(float)/32768*10**(MN['sfx'][n]/20)*v)
    y=np.zeros(max(len(x) for x in L))
    for x in L: y[:len(x)]+=x
    f=.89/np.abs(y).max(); MO['sfx'][k]=round(-db(f)-db(ASK[k]),1); w=wave.open(OLD+k+'.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100); w.writeframes(np.round(y*f*32767).astype('<i2').tobytes()); w.close()
heap('learn',[('thud',.6),('win',.7),('pickup',.6)]); heap('learn_fine',[('thud',.6),('win',.7),('reward',.5)]); heap('learn_grand',[('thud',.6),('win',.7),('summon',.8)])
def mp3(src,dst,loop):
    b=subprocess.run(['ffmpeg','-v','error','-i',src,'-f','f32le','-ac','2','-ar','44100','-'],capture_output=True,check=True).stdout; x=np.frombuffer(b,'<f4').reshape(-1,2); n=len(x)
    if loop: x=np.concatenate([x,x[:44100//2]])
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar','44100','-i','-','-c:a','libmp3lame','-b:a','160k',dst],input=x.astype('<f4').tobytes(),check=True); return round(n/44100,4)
# pictures: cells of 48
I=json.load(open(ROOT+'/data/icons24.json')); T=json.load(open(ROOT+'/data/turf.json')); A=ROOT+'/assets/'; ic=Image.open(A+'ui/icons24.png').convert('RGBA'); tf=Image.open(A+'world/turf.png').convert('RGBA'); cells=[]; where={}
def pic(p):
    if p in where: return where[p]
    c=Image.new('RGBA',(48,48),(0,0,0,0))
    if p.startswith('t:'):
        x,y=T['at'][p[2:]]; q=T['size']; a=tf.crop((x*q+200,y*q+200,x*q+224,y*q+224)).resize((48,48),0); m=Image.new('L',(48,48),255)
        for i,j in ((0,0),(2,0),(0,2)):
            for u in range(2):
                for v in range(2):
                    for X,Y in ((i+u,j+v),(47-i-u,j+v),(i+u,47-j-v),(47-i-u,47-j-v)): m.putpixel((X,Y),0)
        c.paste(a,(0,0),m)
    elif p=='p:floor':
        a=Image.new('RGB',(24,24),(138,92,58))
        for y in range(24):
            for x in range(24):
                r=y//6; edge=y%6==5; seam=(x==(5+r*9)%24) and not edge; col=(96,60,38) if edge or seam else [(150,102,64),(140,94,58),(158,110,70),(144,98,62)][r]
                if not edge and not seam and (x*7+r*13+y*3)%11==0: col=tuple(v-12 for v in col)
                a.putpixel((x,y),col)
        c.paste(a.resize((48,48),0),(0,0))
    elif p.startswith('f:'):
        a=Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'pic','%s.png'%p[2:])).convert('RGBA'); a=a.crop(a.getbbox())
        if a.width<=24 and a.height<=24: a=a.resize((a.width*2,a.height*2),0)
        if a.width>48: l=a.width-48 if False else 0; a=a.crop((l,0,l+48,a.height))
        if a.height>48: a=a.crop((0,0,a.width,48))
        c.paste(a,((48-a.width)//2,48-a.height if a.height>40 else (48-a.height)//2+2),a)
    else: x,y=I[p]; c=ic.crop((x,y,x+24,y+24)).resize((48,48),0)
    cells.append(c); where[p]=len(cells)-1; return where[p]
out={'sections':[],'amb':[],'music':[],'again':'2026-12-30T07:28:14Z','redone':'2026-12-31T01:33:44Z'}; size=0
for sec,title,L in S:
    names=[k for k,_,_ in L]; n=pack(sec,names,NEW,MN,'new'); o=pack(sec,names,OLD,MO,'old'); out['sections'].append({'id':sec,'title':title,'sounds':[{'k':k,'n':lab,'p':pic(p),'new':n[k],'old':o.get(k)} for k,lab,p in L]})
for k,lab,p in AMB:
    d=mp3(NEW+k+'.ogg',OUT+'audio/new-%s.mp3'%k,True); d2=mp3(OLD+k+'.ogg',OUT+'audio/old-%s.mp3'%k,True); out['amb'].append({'k':k,'n':lab,'p':pic(p),'new':[d,MN['amb'][k]],'old':[d2,MO['amb'].get(k,-12)]})
# the songs: three to five minutes each, so they are played as they come in, never loaded whole; at says where their parts begin. (Their marks from before are about the old songs: since.)
LONG=json.load(open(ROOT+'/data/songs.json')); SONGS='2027-01-01T22:30:00Z'; out['since']={k:SONGS for _,L in MUS for k,_,_ in L}
def song(k):
    dst=OUT+'audio/%s.mp3'%k; src=NEW+k+'.ogg'
    if not os.path.exists(dst) or os.path.getmtime(dst)<os.path.getmtime(src): subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-c:a','libmp3lame','-b:a','112k','-joint_stereo','1',dst],check=True)
for title,L in MUS: out['music'].append({'title':title,'songs':[(song(k),{'k':k,'n':lab,'p':pic(p),'long':round(LONG[k]['long'],1),'at':LONG[k]['at'],'g':MN['music'][k]})[1] for k,lab,p in L]})
for f in glob.glob(OUT+'audio/music_*.mp3'):
    if os.path.basename(f)[:-4] not in out['since']: os.remove(f)
W=16; H=(len(cells)+W-1)//W; at=Image.new('RGBA',(W*48,H*48),(0,0,0,0))
for i,c in enumerate(cells): at.paste(c,(i%W*48,i//W*48))
at.save(OUT+'pictures.png'); out['cells']=[W,H]; open(OUT+'sounds.json','w').write(json.dumps(out,separators=(',',':'))); print(len(cells),'pictures',at.size,os.path.getsize(OUT+'sounds.json'),'bytes');
