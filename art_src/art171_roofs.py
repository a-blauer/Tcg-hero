# 1.7.0: draws the village buildings again (art97_outposts, art98_villages) and lays each into its own place in assets/world/props.png: python3 art171_roofs.py install
import sys; sys.path.insert(0,'/home/claude/tcg-hero/art_src')
import art97_outposts as A, art98_villages as B
from PIL import Image,ImageDraw
import json
P=json.load(open('/home/claude/tcg-hero/data/props.json'))
Z=['meadow','forest','autumn','coast','swamp','fungal','steppe','desert','barrens','volcanic','crystal','tundra']
im={}
for M,pre in ((B,['hall_','store_']),(A,['hut_','tower_'])):
    im.update(M.build([p+z for p in pre for z in Z]))
im.update(A.build(['ruin_keep','forge_great','dig_pit','dig_pit_slate']))
im['chained_drake']=None

# the chained drake: the drake itself as it stands, held by its neck and a hind leg to an iron stake
import numpy as np, os
R='/home/claude/tcg-hero/'; RP=json.load(open(R+'data/palette.json'))['ramps']
def C(n,i): h=RP[n][i]; return tuple(int(h[j:j+2],16) for j in (1,3,5))+(255,)
d=Image.open(R+'assets/creatures/ember_drake.png').convert('RGBA'); z=next(e['size'] for e in json.load(open(R+'data/creatures.json')) if e['id']=='ember_drake'); d=d.crop((8*z,0,9*z,z)); d=d.crop(d.getbbox())
c=Image.new('RGBA',(66,52),(0,0,0,0)); g=ImageDraw.Draw(c); g.ellipse((8,43,60,51),fill=(26,20,36,92)); c.alpha_composite(d,((60-d.width),max(0,48-d.height)))
for (x0,y0,x1,y1) in ((8,34,44,26),(8,40,24,45)):
    n=max(abs(x1-x0),abs(y1-y0))//2
    for i in range(n+1): x=x0+(x1-x0)*i/n; y=y0+(y1-y0)*i/n+4*np.sin(np.pi*i/n); g.rectangle((x,y,x+1,y+1),fill=C('iron',4 if i%2 else 2)); g.point((x,y+2),C('ink',0))
g.rectangle((5,28,9,50),fill=C('ink',0)); g.rectangle((6,28,8,49),fill=C('iron',3)); g.line((6,29,6,48),fill=C('iron',5)); g.rectangle((4,30,10,32),fill=C('iron',2)); g.rectangle((4,26,10,28),fill=C('iron',4))
im['chained_drake']=c
# grass, stones and roots on the mounds over the dungeons' mouths and the caves
AT=Image.open(R+'assets/world/props.png').convert('RGBA')
def ramps_of(px):
    out={}
    for n,r in RP.items():
        if n in ('neutral',) or n.endswith('_h'): continue
        for i in range(len(r)): out.setdefault(C(n,i)[:3],[]).append((n,i))
    return out
CO=ramps_of(None)
def earthy(k, seed, want):
    p=P[k]; pl=R+'art_src/mounds171/%s.png'%k      # (as they were first drawn: kept, so that running this twice does not texture them twice)
    if not os.path.exists(pl): os.makedirs(os.path.dirname(pl),exist_ok=True); AT.crop((p['x'],p['y'],p['x']+p['w'],p['y']+p['h'])).save(pl)
    q=np.array(Image.open(pl).convert('RGBA')); H,Wd=q.shape[:2]; rg=np.random.RandomState(seed); col=q[...,:3].astype(int); a=q[...,3]>0; code=(col[...,0]<<16)|(col[...,1]<<8)|col[...,2]; code[~a]=-1
    flat=np.ones((H,Wd),bool)
    for dy,dx in ((0,1),(1,0),(0,-1),(-1,0),(1,1),(-1,-1),(0,2),(2,0)): flat&=np.roll(np.roll(code,dy,0),dx,1)==code
    flat&=a; yy,xx=np.mgrid[0:H,0:Wd]; bl=A.blobs(xx.astype(float),yy.astype(float),7,seed); new=q.copy()
    def step(y,x,d):
        c=tuple(int(v) for v in q[y,x,:3]); o=[t for t in CO.get(c,[]) if t[0] in want]
        if not o: return None
        n,i=o[0]; return C(n,max(0,min(len(RP[n])-1,i+d)))
    for y in range(H):
        for x in range(Wd):
            if flat[y,x] and (bl[y,x]<.28 or bl[y,x]>.76): c=step(y,x,-1 if bl[y,x]<.28 else 1); new[y,x]=c if c else new[y,x]
    ys,xs=np.where(flat); 
    for i in rg.permutation(len(ys))[:len(ys)//17]:                       # tufts and chips
        y,x=ys[i],xs[i]; o=[t[0] for t in CO.get(tuple(int(v) for v in q[y,x,:3]),[]) if t[0] in want]
        if not o: continue
        green=any(w in o[0] for w in ('leaf','grass','reed','moss'))
        for dy,dx,d in (((0,0,2),(-1,0,1),(0,2,2),(-1,2,1),(0,1,-1)) if green else ((0,0,-2),(0,1,-2),(-1,0,1),(-1,1,1),(1,1,-1))):
            Y,X=y+dy,x+dx
            if 0<=Y<H and 0<=X<Wd and flat[Y,X]: c=step(Y,X,d); new[Y,X]=c if c else new[Y,X]
    return Image.fromarray(new)
ORG=[r for r in RP if any(w in r for w in ('leaf','grass','reed','moss','soil','dirt','mud','stone','slate','basalt','barrens','clay','sand','coal','ice','obsidian','iron','bark'))]
for j,k in enumerate(['mouth_meadow','mouth_forest','mouth_steppe','mouth_barrens','mouth_autumn','mouth_volcanic','mouth_crystal','cave_mouth','den','lm_mine','lm_dolmen','lm_dolmen_steppe','lm_sand_arch','lm_storm_spire']): im[k]=earthy(k,j+3,ORG)
bad=[(k,(v.width,v.height),(P[k]['w'],P[k]['h'])) for k,v in im.items() if (v.width,v.height)!=(P[k]['w'],P[k]['h'])]
print('sizes differ:',bad)
W=Image.new('RGB',(1900,1700),(108,146,84)); x=y=h=0
for k,c in im.items():
    c=c.resize((c.width*2,c.height*2),0)
    if x+c.width>1890: x=0;y+=h+4;h=0
    W.paste(c,(x,y),c); x+=c.width+6; h=max(h,c.height)
W.crop((0,0,1900,min(1700,y+h))).save('/tmp/c1.png')
if 'install' in sys.argv:
    R='/home/claude/tcg-hero/'; a=Image.open(R+'assets/world/props.png').convert('RGBA')
    extra=[]
    for k,c in im.items():
        p=P[k]
        if (c.width,c.height)!=(p['w'],p['h']):
            y0=a.height; b=Image.new('RGBA',(a.width,y0+c.height+1)); b.paste(a,(0,0)) if not extra else None; extra.append((k,c)); continue
        a.paste(Image.new('RGBA',c.size,(0,0,0,0)),(p['x'],p['y'])); a.paste(c,(p['x'],p['y']))
    x=0; y0=a.height; b=Image.new('RGBA',(a.width,y0+max([c.height for k,c in extra]+[0])+1)); b.paste(a,(0,0))
    for k,c in extra: b.paste(c,(x,y0)); P[k].update(x=x,y=y0,w=c.width,h=c.height); x+=c.width+1
    print(x,b.size); b.save(R+'assets/world/props.png'); json.dump(P,open(R+'data/props.json','w'))
