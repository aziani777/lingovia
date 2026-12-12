import json, subprocess, concurrent.futures as cf
cuts=json.load(open('cuts.json')); R='/home/user/lingovia/assets/lessons/youssef/'
ENC=['-c:v','libx264','-crf','23','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart']
def dest(k): return R+('fr/'+k+'.mp4' if k.startswith('g_') else 'fr-en/A0-1/'+k+'.mp4')
def seg(k,out,audio=True):
    t,L,f0,n=cuts[k]
    a=['-filter_complex',f'[0:v]trim=start_frame={f0}:end_frame={f0+n},setpts=PTS-STARTPTS[v]'+(f';[1:a]atrim=start={t}:end={t+L},asetpts=PTS-STARTPTS[a]' if audio else ''),'-map','[v]']+(['-map','[a]','-c:a','aac','-b:a','96k'] if audio else ['-an'])
    subprocess.run(['ffmpeg','-v','error','-y','-i','fixed.mp4','-i','synced.mp4']+a+ENC+[out],check=True,timeout=300)
def one(k):
    if k in ('idle','blink','tail'): return k
    seg(k,dest(k)); return k
with cf.ThreadPoolExecutor(4) as ex: print(len(list(ex.map(one,cuts))),'clips cut')
seg('idle','idle_seg.mp4',False); seg('blink','blink_seg.mp4',False)
open('idle.txt','w').write("file 'idle_seg.mp4'\nfile 'idle_seg.mp4'\nfile 'idle_seg.mp4'\nfile 'blink_seg.mp4'\n")
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','idle.txt','-an']+ENC+[R+'idle.mp4'],check=True)
