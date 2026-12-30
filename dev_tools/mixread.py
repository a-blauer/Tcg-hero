"""How loud music, backgrounds and effects were in the stretches mixfilm.gd kept (LUFS; a fight should come to about -18, music at least 8 under your blows)."""
import sys,glob,os,re,numpy as np; F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','art_src','foley'); sys.path.insert(0,F); os.chdir(F)
from kit90 import biquad,hp
def mom(x,win=.4,hop=.1,sr=44100):
    y=hp(biquad(x,'highshelf',1500,.707,4.0),38); c=np.cumsum(np.insert(y*y,0,0)); w=int(win*sr); h=int(hop*sr); i=np.arange(0,max(1,len(y)-w),h); return -.691+10*np.log10(np.maximum((c[i+w]-c[i])/w,1e-10))
S={}
for p in sorted(glob.glob('/tmp/mixf/*.f32')):
    t,s,b=re.match(r'(.*?)_(.*)_(\w+)\.f32',os.path.basename(p)).groups(); S.setdefault((t,s),{})[b]=np.fromfile(p,'<f4').astype(float)
for (t,s),d in S.items():
    if sys.argv[1:] and t not in sys.argv[1:]: continue
    n=min(len(v) for v in d.values()); out=[]
    for b in ('Music','Amb','SFX'):
        m=mom(d[b][:n]); q=mom(d[b][:n],.1,.05); out.append('%s half %6.1f most %6.1f'%(b,np.median(m),q.max()))
    a=sum(d[b][:n] for b in d); m=mom(a); g=m[m>m.max()-30]; print('%-5s %-6s %4.1f s | %s | all together %6.1f, peak %.2f'%(t,s,n/44100,' | '.join(out),10*np.log10(np.mean(10**(g/10))),abs(a).max()))
