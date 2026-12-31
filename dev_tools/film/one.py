import sys; sys.path.insert(0,'/tmp/w/film2')
import cutlib as c, numpy as np
from PIL import Image, ImageDraw
# one.py out scale cols take:frame[:x:y:k] ...   (single pictures as the film would show them)
out,sc,cols=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]); L=[a.split(':') for a in sys.argv[4:]]; w,h=int(1920*sc),int(1080*sc); S=Image.new('RGB',(cols*w,((len(L)+cols-1)//cols)*(h+12)),(18,14,22)); D=ImageDraw.Draw(S)
for i,q in enumerate(L):
    fr=next(c.take(q[0]).frames(int(q[1]),1))
    if len(q)>4: fr=c.crop_of(fr,(int(q[2]),int(q[3]),float(q[4])))
    S.paste(Image.fromarray(np.array(fr)).resize((w,h),Image.LANCZOS),((i%cols)*w,(i//cols)*(h+12)+12)); D.text(((i%cols)*w+3,(i//cols)*(h+12)),' '.join(q),fill=(255,235,190))
S.save(out); print(S.size)
