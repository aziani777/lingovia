# how much the lips move, frame by frame, with the head followed over the whole picture
import subprocess,numpy as np,cv2
def frames(f):
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-vf','scale=288:384','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,384,288)
def lipmove(f):
    a=frames(f); t=a[0][85:135,105:185]; boxes=[]; ctl=[]; score=[]
    for fr in a:
        r=cv2.matchTemplate(fr[20:260,20:268],t,cv2.TM_CCOEFF_NORMED); _,mx,_,loc=cv2.minMaxLoc(r); dx=loc[0]+20-105; dy=loc[1]+20-85; score.append(mx)
        ys,xs=min(max(143+dy,0),344),min(max(118+dx,0),224); boxes.append(fr[ys:ys+40,xs:xs+64].astype(float))
        yc,xc=min(max(100+dy,0),360),min(max(118+dx,0),224); ctl.append(fr[yc:yc+24,xc:xc+64].astype(float))   # nose and cheeks: moves with the head, not with speech
    b=np.array(boxes); c=np.array(ctl); m=np.r_[0,np.abs(np.diff(b,axis=0)).mean((1,2))]; k=np.r_[0,np.abs(np.diff(c,axis=0)).mean((1,2))]
    return np.clip(m-k,0,None), np.array(score)
def envelope(f,n):
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-f','s16le','-ac','1','-ar','16000','-'],capture_output=True).stdout
    a=np.frombuffer(raw,np.int16).astype(float)/32768; return np.array([np.sqrt(np.mean(a[int(i/25*16000):int((i+1)/25*16000)]**2)) if int((i+1)/25*16000)<=len(a) else 0 for i in range(n)])
def check(f):
    """seconds of speech during which the lips do not move, and the longest such stretch"""
    m,sc=lipmove(f); e=envelope(f,len(m)); loud=e>max(e.max()*0.06,0.004); act=np.convolve(m,np.ones(7)/7,'same')>0.6
    if loud.sum()<5: return None
    idx=np.nonzero(loud)[0]; s,t=idx[0],idx[-1]; sp=np.zeros(len(m),bool); sp[s:t+1]=True
    lo=np.convolve(loud.astype(float),np.ones(3)/3,'same')>0.6   # sound that lasts, not a click
    dead=lo&sp&~act; run=best=0
    for x in dead:
        run=run+1 if x else 0; best=max(best,run)
    la=np.nonzero(act&sp)[0]; early=int(t-la[-1]) if len(la) else int(t-s)
    return {'speech':int(t-s+1),'dead':int(dead.sum()),'longest':int(best),'early':early,'track':float(sc.min())}
if __name__=='__main__':
    import sys
    for k in sys.argv[1:]:
        m,sc=lipmove(f'all/{k}.mp4'); e=envelope(f'all/{k}.mp4',len(m)); print(k,check(f'all/{k}.mp4')); print(' levres:',[round(float(x),1) for x in np.convolve(m,np.ones(5)/5,'same')[::4]]); print(' son   :',[int(x*100) for x in e[::4]])
