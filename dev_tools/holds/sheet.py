# python3 sheet.py OUT.png SCALE FILE.png ...: a row for each moment, the eight sides across, one block a file
import sys
from PIL import Image, ImageDraw
o,K=sys.argv[1],int(sys.argv[2]); N=['E','SE','S','SW','W','NW','N','NE']; x0,x1,y0,y1=8,54,8,62; w,h=(x1-x0)*K,(y1-y0)*K
A=sys.argv[3:]; rows=[]
for f in A:
    im=Image.open(f).convert('RGB'); im=im.resize((im.width//2,im.height//2),0); C=im.width//62
    for c in range(C):
        r=Image.new('RGB',(w*8,h+12),(30,30,30)); d=ImageDraw.Draw(r)
        for i in range(8): r.paste(im.crop((c*62+x0,i*76+y0,c*62+x1,i*76+y1)).resize((w,h),0),(i*w,12)); d.text((i*w+3,0),'%s %s %s'%(f.split('/')[-1][:-4].split('_',1)[-1],N[i],'rest' if c==0 else 'walk %d'%c),fill=(255,255,255))
        rows.append(r)
out=Image.new('RGB',(w*8,sum(r.height for r in rows))); y=0
for r in rows: out.paste(r,(0,y)); y+=r.height
out.save(o); print(out.size)
