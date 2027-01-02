# on the pod: lips against the sound on every clip, cut once the tutor is back at rest, keep the best take, list what to redo
import subprocess,numpy as np,json,os,sys
sys.path.insert(0,'/workspace'); from lipmove import check,frames
CL=json.load(open('/workspace/in/clips.json')); ids=json.load(open(sys.argv[1])); os.makedirs('/workspace/cut',exist_ok=True)
P='/workspace/cut/cuts.json'; cuts=json.load(open(P)) if os.path.exists(P) else {}
def load(f,vf,w,h):
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-vf',vf,'-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,h,w).astype(float)
score=lambda r: 2*r['early']+r['longest']+(100 if r['dead']>0.5*r['speech'] else 0)
bad=[]
for k in ids:
    f=f'/workspace/out/{k}.mp4'
    if not os.path.exists(f): bad.append(k); continue
    r=check(f)
    if r is None: bad.append(k); continue
    if k in cuts and score(cuts[k])<=score(r):
        if cuts[k]['longest']>=12 or cuts[k]['early']>=6: bad.append(k)
        continue
    m=CL[k]; a=load(f,'scale=144:192',144,192); mo=load(f,'crop=130:80:235:285',130,80); n=len(a)
    d=np.abs(a-a[0]).mean((1,2)); dm=np.abs(mo-mo[0]).mean((1,2)); mv=np.r_[0,np.abs(np.diff(mo,axis=0)).mean((1,2))]; e1=int((0.5+m['speech'])*25)
    st=max([i for i in range(0,9) if d[i]<2.0 and dm[i]<5] or [0]); ok=lambda i: all(d[j]<3.5 and dm[j]<4.5 and mv[j]<1.2 for j in range(i,min(n,i+5)))
    en=next((i for i in range(min(n-1,e1+7),n-4) if ok(i)), n-1)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-vf',f'trim=start_frame={st}:end_frame={en+1},setpts=PTS-STARTPTS','-af',f'atrim=start={st/25}:end={(en+1)/25},asetpts=PTS-STARTPTS','-c:v','libx264','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','64k','-ac','1',f'/workspace/cut/{k}.mp4'],check=True)
    r.update({'cut':[int(st),int(en)],'n':int(n),'endpose':round(float(d[en]),1)}); cuts[k]=r
    if r['longest']>=12 or r['early']>=6: bad.append(k)
json.dump(cuts,open(P,'w')); json.dump(bad,open('/workspace/in/bad.json','w')); print('CUTQC2',len(ids),'bad',len(bad),flush=True)
