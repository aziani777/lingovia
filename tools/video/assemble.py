# Every clip starts and ends on the very same picture: the body video is played forward for half the clip, then backward.
import subprocess, math, json, sys
order=sys.argv[1].split(','); src='/home/user/lingovia/assets/avatars/youssef/live.mp4'
run=lambda *a: subprocess.run(a,check=True,capture_output=True)
t=0; cuts={}; vl=open('v.txt','w'); al=open('a.txt','w')
for k in order:
    if k=='idle': h=20
    else:
        d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',k+'.mp3'],capture_output=True,text=True).stdout)
        h=math.ceil((d+0.42)*24/2)
    n=2*h; L=n/24
    run('ffmpeg','-v','error','-y','-i',src,'-filter_complex',f'[0:v]trim=end_frame={h},setpts=PTS-STARTPTS,split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1[o]','-map','[o]','-an','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-r','24',f'v_{k}.mp4')
    if k=='idle': run('ffmpeg','-v','error','-y','-f','lavfi','-i','anullsrc=r=44100:cl=mono','-t',str(L),f'a_{k}.wav')
    else: run('ffmpeg','-v','error','-y','-i',k+'.mp3','-af',f'adelay=120,apad,atrim=0:{L}','-ar','44100','-ac','1',f'a_{k}.wav')
    vl.write(f"file 'v_{k}.mp4'\n"); al.write(f"file 'a_{k}.wav'\n"); cuts[k]=[round(t,4),round(L,4)]; t+=L
vl.close(); al.close()
run('ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','v.txt','-c','copy','all.mp4')
run('ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','a.txt','-b:a','160k','all.mp3')
json.dump(cuts,open('cuts.json','w')); print(round(t,2), cuts)
