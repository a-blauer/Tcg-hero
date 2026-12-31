import sys; sys.path.insert(0,'/tmp/w/film2')
import cutlib as c, numpy as np
from PIL import Image, ImageDraw
# rows.py out scale per take:first:count[:x:y:k] ...
out,sc,per=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]); L=[a.split(':') for a in sys.argv[4:]]; w,h=int(1920*sc),int(1080*sc); S=Image.new('RGB',(per*w,len(L)*(h+12)),(18,14,22)); D=ImageDraw.Draw(S)
for r,q in enumerate(L):
    t=c.take(q[0]); a,n=int(q[1]),int(q[2]); st=max(1,n//per)
    for k,fr in enumerate(t.frames(a,per,st)):
        if fr is None: continue
        if len(q)>5: fr=c.crop_of(fr,(int(q[3]),int(q[4]),int(q[5])))
        S.paste(Image.fromarray(np.array(fr)).resize((w,h),Image.LANCZOS),(k*w,r*(h+12)+12)); D.text((k*w+3,r*(h+12)),'%s %d'%(q[0],a+k*st),fill=(255,235,190))
S.save(out); print(S.size)
