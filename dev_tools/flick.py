# finds what flickers in a film of the game: python3 flick.py film.avi first last (picture numbers)
import subprocess,sys,numpy as np
f,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); W,H=320,180
p=subprocess.run(['ffmpeg','-v','error','-i',f if '/' in f else '/tmp/film/%s.avi'%f,'-vf','select=between(n\\,%d\\,%d),scale=%d:%d:flags=area,format=gray'%(a,b,W,H),'-vsync','0','-f','rawvideo','-'],capture_output=True).stdout
v=np.frombuffer(p,np.uint8).reshape(-1,H,W).astype(float); n=len(v)
# one-frame oddities: a frame that differs from both its neighbours while they agree with each other
out=[]
for i in range(1,n-1):
    d=np.abs(v[i]-v[i-1]); e=np.abs(v[i]-v[i+1]); s=np.abs(v[i-1]-v[i+1]); odd=(np.minimum(d,e)>14)&(s<6); out.append((odd[24:160].sum(),a+i))
out.sort(reverse=True); print(f,n,'frames; most one-frame changes (pixels of 320x180):',[(int(c),k) for c,k in out[:10]])
m=v.mean((1,2)); dm=np.abs(np.diff(m)); j=np.argsort(-dm)[:6]; print('   biggest jumps in brightness:',[(round(dm[q],2),a+int(q)+1) for q in j])
