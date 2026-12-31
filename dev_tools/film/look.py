"""python3 -I lo.py take out.png scale cols first last step: pictures of a take side by side, each with its number"""
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
tk, out, sc, cols, a, z, st = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7])
src = '/tmp/film/%s.avi' % tk; q = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip().split(','); W, H = int(q[0]), int(q[1]); w, h = int(W * sc), int(H * sc)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', '%.4f' % max(0, a / 30 - .004), '-i', src, '-frames:v', str(z - a + 1), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE); T = []
for i in range(a, z + 1):
    d = p.stdout.read(W * H * 3)
    if len(d) < W * H * 3: break
    if (i - a) % st == 0:
        im = Image.fromarray(np.frombuffer(d, np.uint8).reshape(H, W, 3)).resize((w, h), Image.LANCZOS if sc < 1 else Image.NEAREST); ImageDraw.Draw(im).text((4, 2), str(i), fill=(255, 255, 0), font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15), stroke_width=2, stroke_fill=(0, 0, 0)); T.append(im)
R = Image.new('RGB', (cols * w, ((len(T) + cols - 1) // cols) * h))
for k, im in enumerate(T): R.paste(im, ((k % cols) * w, (k // cols) * h))
R.save(out); print(len(T), R.size)
