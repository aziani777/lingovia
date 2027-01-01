# on the pod: check the mouth on each clip, cut it once the tutor is back at rest, list the clips to redo
import subprocess,numpy as np,json,os,sys,cv2
CL=json.load(open('/workspace/in/clips.json')); ids=json.load(open(sys.argv[1])); os.makedirs('/workspace/cut',exist_ok=True)
P='/workspace/cut/cuts.json'; cuts=json.load(open(P)) if os.path.exists(P) else {}
def load(f,vf,w,h):
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-vf',vf,'-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,h,w)
def openness(a):
    t=a[0][85:135,105:185]; rest=a[0][143:183,118:182].astype(float); out=[]
    for fr in a:
        r=cv2.matchTemplate(fr[55:165,75:215],t,cv2.TM_CCOEFF_NORMED); loc=cv2.minMaxLoc(r)[3]; dx=loc[0]+75-105; dy=loc[1]+55-85; ys,xs=143+dy,118+dx
        out.append(0 if ys<0 or xs<0 or ys+40>384 or xs+64>288 else np.abs(fr[ys:ys+40,xs:xs+64].astype(float)-rest).mean())
    return np.array(out)
bad=[]
for k in ids:
    f=f'/workspace/out/{k}.mp4'
    if not os.path.exists(f): bad.append(k); continue
    m=CL[k]; h=load(f,'scale=288:384',288,384); o=openness(h); s0=12; s1=min(len(o)-1,s0+int(m['speech']*25)); mx=float(o[s0:s1+2].max())
    if mx<12 and cuts.get(k,{}).get('open',0)>=mx: bad.append(k); continue      # keep the better take
    a=load(f,'scale=144:192',144,192).astype(float); mo=load(f,'crop=130:80:235:285',130,80).astype(float); n=len(a)
    d=np.abs(a-a[0]).mean((1,2)); dm=np.abs(mo-mo[0]).mean((1,2)); mv=np.r_[0,np.abs(np.diff(mo,axis=0)).mean((1,2))]; e1=int((0.5+m['speech'])*25)
    st=max([i for i in range(0,9) if d[i]<2.0 and dm[i]<5] or [0]); ok=lambda i: all(d[j]<3.0 and dm[j]<4.0 and mv[j]<1.2 for j in range(i,min(n,i+5)))
    en=next((i for i in range(min(n-1,e1+7),n-4) if ok(i)), n-1)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-vf',f'trim=start_frame={st}:end_frame={en+1},setpts=PTS-STARTPTS','-af',f'atrim=start={st/25}:end={(en+1)/25},asetpts=PTS-STARTPTS','-c:v','libx264','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','64k','-ac','1',f'/workspace/cut/{k}.mp4'],check=True)
    cuts[k]={'cut':[int(st),int(en)],'n':int(n),'open':round(mx,1),'moving':round(float((o[s0:s1+2]>6).mean()),2),'end':round(float(o[-3:].mean()),1)}
    if mx<12: bad.append(k)
json.dump(cuts,open(P,'w')); json.dump(bad,open('/workspace/in/bad.json','w')); print('CUTQC',len(ids),'bad',len(bad),flush=True)
