# how well each boss stands out from its floor: python3 stand.py <folder written by dev_tools/stand.gd> out.png (dE under 12: hard to see)
import sys,glob,os
import numpy as np
from PIL import Image, ImageDraw
def lab(a):
    a=a.astype(float)/255; a=np.where(a>.04045,((a+.055)/1.055)**2.4,a/12.92)
    M=np.array([[.4124,.3576,.1805],[.2126,.7152,.0722],[.0193,.1192,.9505]]); x=a@M.T/np.array([.9505,1,1.089])
    f=np.where(x>.008856,np.cbrt(x),7.787*x+16/116); return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
D=sys.argv[1]; rows=[]; tiles=[]
for f in sorted(glob.glob(D+'/*_a.png')):
    n=os.path.basename(f)[:-6]; a=np.asarray(Image.open(f).convert('RGB').resize((640,360),0)); b=np.asarray(Image.open(f[:-6]+'_b.png').convert('RGB').resize((640,360),0))
    m=np.abs(a.astype(int)-b).max(-1)>18
    try:
        from scipy import ndimage as nd
        g=nd.binary_closing(m,iterations=2); L,k=nd.label(g)
        if k: sz=nd.sum(m,L,range(1,k+1)); big=1+int(np.argmax(sz)); m=m&(L==big)
    except ImportError: pass
    # keep the biggest thing near the middle
    yy,xx=np.nonzero(m)
    if len(yy)<50: print(n,'nothing'); continue
    la,lb=lab(a),lab(b); d=np.sqrt(((la-lb)**2).sum(-1)); dm=d[m]
    # edge: boss pixels beside ground
    e=m&~(np.roll(m,1,0)&np.roll(m,-1,0)&np.roll(m,1,1)&np.roll(m,-1,1))
    rows.append((n,np.median(dm),(dm<12).mean(),np.median(np.abs(la[...,0]-lb[...,0])[m]),la[...,0][m].mean(),lb[...,0][m].mean(),m.sum()))
    y0,y1=int(np.percentile(yy,1)),int(np.percentile(yy,99)); x0,x1=int(np.percentile(xx,1)),int(np.percentile(xx,99)); cy,cx=(y0+y1)//2,(x0+x1)//2
    cy=min(max(cy,80),280); cx=min(max(cx,100),540); t=Image.fromarray(a[cy-80:cy+80,cx-100:cx+100]).resize((400,320),0); ImageDraw.Draw(t).text((4,4),'%s dE %.0f  same %.0f%%'%(n,rows[-1][1],100*rows[-1][2]),fill=(255,255,255)); tiles.append((rows[-1][1],t))
rows.sort(key=lambda r:r[1])
for r in rows: print('%-12s dE %5.1f  near the same %3.0f%%  dL %5.1f  boss L %4.1f  ground L %4.1f  %d px'%(r[0],r[1],100*r[2],r[3],r[4],r[5],r[6]))
tiles.sort(key=lambda t:t[0]); W=5; H=(len(tiles)+W-1)//W; im=Image.new('RGB',(W*404,H*324),(20,16,24))
for i,(k,t) in enumerate(tiles): im.paste(t,((i%W)*404,(i//W)*324))
im.save(sys.argv[2])
