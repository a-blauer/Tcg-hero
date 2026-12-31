import subprocess,sys
from PIL import Image, ImageDraw
# pictures of the finished film: full.py out scale cols n n n ...
out,sc,cols=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]); L=[int(a) for a in sys.argv[4:]]; W,H=int(1920*sc),int(1080*sc); S=Image.new('RGB',(cols*W,((len(L)+cols-1)//cols)*(H+11)),(18,14,22)); D=ImageDraw.Draw(S)
for i,n in enumerate(L):
    p=subprocess.run(['ffmpeg','-v','error','-ss','%.4f'%max(0,n/30-0.004),'-i','/tmp/film/film.mp4','-frames:v','1','-vf','scale=%d:%d:flags=area'%(W,H),'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    S.paste(Image.frombytes('RGB',(W,H),p[:W*H*3]),((i%cols)*W,(i//cols)*(H+11)+11)); D.text(((i%cols)*W+3,(i//cols)*(H+11)-1),'%d'%n,fill=(255,235,190))
S.save(out); print(S.size)
