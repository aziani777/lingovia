# on the pod: cut each clip once the tutor is back at rest with the mouth shut and still, and re-encode it small
import subprocess,numpy as np,json,os,sys
CL=json.load(open('/workspace/in/clips.json')); os.makedirs('/workspace/cut',exist_ok=True); cuts={}
def load(f,vf,w,h):
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-vf',vf,'-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,h,w).astype(float)
for k,m in CL.items():
    f=f'/workspace/out/{k}.mp4'
    if not os.path.exists(f): continue
    a=load(f,'scale=144:192',144,192); mo=load(f,'crop=130:80:235:285',130,80); fh=load(f,'crop=130:50:235:150',130,50); n=len(a)
    d=np.abs(a-a[0]).mean((1,2)); dm=np.abs(mo-mo[0]).mean((1,2)); mv=np.r_[0,np.abs(np.diff(mo,axis=0)).mean((1,2))]; hv=np.r_[0,np.abs(np.diff(fh,axis=0)).mean((1,2))]
    s0=int(0.5*25); s1=int((0.5+m['speech'])*25)
    st=max([i for i in range(0,max(1,s0-3)) if d[i]<2.0 and dm[i]<5] or [0])
    ok=lambda i: all(d[j]<3.0 and dm[j]<4.0 and mv[j]<1.2 for j in range(i,min(n,i+5)))
    en=next((i for i in range(min(n-1,s1+7),n-4) if ok(i)), n-1)
    lips=float((mv[s0:s1]-hv[s0:s1]).mean()); after=float(mv[min(n-1,s1+8):].mean())
    cuts[k]={'cut':[int(st),int(en)],'n':int(n),'lips':round(lips,2),'after':round(after,2),'end':round(float(d[en]),1)}
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-vf',f'trim=start_frame={st}:end_frame={en+1},setpts=PTS-STARTPTS','-af',f'atrim=start={st/25}:end={(en+1)/25},asetpts=PTS-STARTPTS','-c:v','libx264','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','64k','-ac','1',f'/workspace/cut/{k}.mp4'],check=True)
json.dump(cuts,open('/workspace/cut/cuts.json','w')); print('CUT_DONE',len(cuts))
