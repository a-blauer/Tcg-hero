# python3 big.py OUT.png SCALE FILE.png[+FILE.png] COLS SIDES: a few moments and sides, large; e.g. 0,1,3 1,2,3,5,6
import sys
from PIL import Image, ImageDraw
o,K,f=sys.argv[1],int(sys.argv[2]),sys.argv[3]; C=[int(x) for x in sys.argv[4].split(',')]; S=[int(x) for x in sys.argv[5].split(',')]; N=['E','SE','S','SW','W','NW','N','NE']; x0,x1,y0,y1=14,50,14,56; w,h=(x1-x0)*K,(y1-y0)*K
rows=[]
for ff in f.split('+'):
    im=Image.open(ff).convert('RGB'); im=im.resize((im.width//2,im.height//2),0)
    for c in C:
        r=Image.new('RGB',(w*len(S),h+12),(30,30,30)); d=ImageDraw.Draw(r)
        for i,s in enumerate(S): r.paste(im.crop((c*62+x0,s*76+y0,c*62+x1,s*76+y1)).resize((w,h),0),(i*w,12)); d.text((i*w+3,0),'%s %s %s'%(ff.split('/')[-1][:-4],N[s],c),fill=(255,255,255))
        rows.append(r)
out=Image.new('RGB',(rows[0].width,sum(r.height for r in rows))); y=0
for r in rows: out.paste(r,(0,y)); y+=r.height
out.save(o); print(out.size)
