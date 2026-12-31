import subprocess,sys,os,tempfile
from PIL import Image, ImageDraw
# the finished film, one picture a beat: sheet.py out first last step cols scale
out,a,b,st,cols,sc=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),float(sys.argv[6]); W,H=int(1920*sc),int(1080*sc)
p=subprocess.run(['ffmpeg','-v','error','-i','/tmp/film/film.mp4','-vf',"select='between(n,%d,%d)*not(mod(n-%d,%d))',scale=%d:%d:flags=area"%(a,b,a,st,W,H),'-vsync','0','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
n=len(p)//(W*H*3); S=Image.new('RGB',(cols*W,((n+cols-1)//cols)*(H+11)),(18,14,22)); D=ImageDraw.Draw(S)
for i in range(n): S.paste(Image.frombytes('RGB',(W,H),p[i*W*H*3:(i+1)*W*H*3]),((i%cols)*W,(i//cols)*(H+11)+11)); D.text(((i%cols)*W+3,(i//cols)*(H+11)-1),'%d'%(a+i*st),fill=(255,235,190))
S.save(out); print(S.size,n)
