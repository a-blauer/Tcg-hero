import subprocess,sys
sys.argv=['x']+sys.argv[1:]; sys.path.insert(0,'/tmp/w/film2')
import numpy as np
from PIL import Image, ImageDraw
import json
# every cut of the finished film: the last three pictures before it and the first three after it. cuts.py film out first last (numbers of the cuts)
film,out,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); L=json.load(open('/tmp/film/cuts.json'))[a:b]; W,H=320,180
S=Image.new('RGB',(6*W,len(L)*(H+11)),(18,14,22)); D=ImageDraw.Draw(S)
for r,(nm,t) in enumerate(L):
    p=subprocess.run(['ffmpeg','-v','error','-ss','%.4f'%max(0,(t-3)/30-0.004),'-i',film,'-frames:v','6','-vf','scale=%d:%d:flags=area'%(W,H),'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    for i in range(min(6,len(p)//(W*H*3))): S.paste(Image.frombytes('RGB',(W,H),p[i*W*H*3:(i+1)*W*H*3]),(i*W,r*(H+11)+11)); D.text((i*W+3,r*(H+11)-1),'%s %d'%(nm if i>=3 else 'before',t-3+i),fill=(255,235,190) if i>=3 else (170,170,190))
S.save(out); print(S.size)
