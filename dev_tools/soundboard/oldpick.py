"""the thirteen: 'before' on the board is what he heard and did not like (1.29.1)"""
import subprocess,os,re,json,glob
O='/tmp/snd/old/'; R='d74ff86'; G=['git','-C','/home/claude/tcg-dig']; names='cave_in chest pickup burst ray blink c_hurt coin pack_tear confirm reward level_up amb_cave'.split()
L=subprocess.run(G+['ls-tree','--name-only',R,'assets/audio/'],capture_output=True,text=True).stdout.split(); mix=json.loads(subprocess.run(G+['show',R+':data/audio_mix.json'],capture_output=True).stdout); mo=json.load(open(O+'mixdig.json'))
for k in names:
    for p in glob.glob(O+k+'*'):
        if re.fullmatch(re.escape(k)+r'(_\d+)?\.(wav|ogg)',os.path.basename(p)): os.remove(p)
    n=0
    for f in L:
        b=os.path.basename(f)
        if re.fullmatch(re.escape(k)+r'(_\d+)?\.(wav|ogg)',b): open(O+b,'wb').write(subprocess.run(G+['show',R+':'+f],capture_output=True).stdout); n+=1
    if k.startswith('amb'): mo['amb'][k]=mix['amb'][k]
    else: mo['sfx'][k]=mix['sfx'][k]
    print(k,n)
json.dump(mo,open(O+'mixdig.json','w'))
