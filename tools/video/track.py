"""Two repairs on a filmed lesson, done on the pictures after the lip sync:
 - the mouth is drawn a little narrower (the lip sync opens it across the whole width of the smile);
 - the slow blink at the start of the body video is removed (open eyes are put back), so that no clip turns round on half-closed eyes."""
import cv2, numpy as np, json, sys
SRC='/home/user/lingovia/assets/avatars/youssef/live.mp4'
def frames(p):
    cap=cv2.VideoCapture(p); out=[]
    while True:
        ok,f=cap.read()
        if not ok: break
        out.append(f)
    return out
src=frames(SRC); H,W=src[0].shape[:2]
g=[cv2.cvtColor(f,cv2.COLOR_BGR2GRAY) for f in src]
# Where the eyes and the mouth are in each source frame. The head nods and turns, so one shift for the whole face is not enough:
# the eyes are followed by the points of the eyebrows just above them, the mouth by the points of the moustache and beard around it,
# from one frame to the next (optical flow), and a small move-turn-resize is fitted to each group.
def follow(box, hole=None):
    x0,y0,x1,y1=box; m=np.zeros((H,W),np.uint8); m[y0:y1,x0:x1]=255
    if hole is not None: m[hole>0.2]=0
    p0=cv2.goodFeaturesToTrack(g[0],60,0.01,4,mask=m).reshape(-1,2).astype(np.float32)
    Ms=[np.array([[1,0,0],[0,1,0]],np.float32)]; ref=p0.copy(); cur=p0.copy()
    for i in range(1,len(g)):
        nxt,st,_=cv2.calcOpticalFlowPyrLK(g[i-1],g[i],cur.reshape(-1,1,2),None,winSize=(21,21),maxLevel=3)
        back,st2,_=cv2.calcOpticalFlowPyrLK(g[i],g[i-1],nxt,None,winSize=(21,21),maxLevel=3)
        ok=(st.ravel()==1)&(st2.ravel()==1)&(np.abs(back.reshape(-1,2)-cur).max(1)<1.5)
        cur=nxt.reshape(-1,2)
        if ok.sum()>=6: ref,cur=ref[ok],cur[ok]
        M,_=cv2.estimateAffinePartial2D(ref,cur,method=cv2.RANSAC,ransacReprojThreshold=2.0)
        Ms.append(M.astype(np.float32) if M is not None else Ms[-1])
    return Ms
def at(M,x,y): return float(M[0,0]*x+M[0,1]*y+M[0,2]), float(M[1,0]*x+M[1,1]*y+M[1,2])
MOUTH=(270,262); EYES=((247,213),(292,213))     # in frame 0
_em=np.zeros((H,W),np.float32)
for (x,y) in EYES: cv2.ellipse(_em,(x,y),(23,14),0,0,360,1,-1)
TE=follow((212,178,330,212),_em)      # the eyebrows
TM=follow((225,238,318,300))          # moustache, lips' surround and beard
T=TE
BLINK=range(5,38)                               # the slow blink of the source
def eye_mask():
    m=np.zeros((H,W),np.float32)
    for (x,y) in EYES: cv2.ellipse(m,(x,y),(21,13),0,0,360,1,-1)
    return cv2.GaussianBlur(m,(0,0),3)
EM=eye_mask()
def open_eyes(img,j):
    """Puts the open eyes of frame 0 on a picture whose head is where it is in source frame j."""
    M=T[j]; warped=cv2.warpAffine(src[0],M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
    m=cv2.warpAffine(EM,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)[...,None]
    return (img*(1-m)+warped*m).astype(np.uint8)
def narrow(img,j,k=0.84,rx=62,ry=34):
    """Draws the mouth narrower: the picture is squeezed sideways around the mouth, fully at its centre and not at all at the edge of the zone."""
    cx,cy=at(TM[j],*MOUTH); x0,x1,y0,y1=int(cx-rx-20),int(cx+rx+20),int(cy-ry-10),int(cy+ry+10)
    ys,xs=np.mgrid[y0:y1,x0:x1].astype(np.float32)
    u=(xs-cx)/(rx+20); v=(ys-cy)/(ry+10)
    w=np.clip(1-(u*u+v*v),0,1)**1.5                      # 1 at the mouth's centre, 0 at the edge
    mapx=cx+(xs-cx)*(1+(1/k-1)*w); roi=cv2.remap(img,mapx,ys,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    out=img.copy(); out[y0:y1,x0:x1]=roi; return out
def index_map(cuts):
    """For each frame of the filmed lesson, the source frame its body comes from (each clip goes forward, then back)."""
    idx=[]
    for k,(t,L) in cuts.items():
        n=round(L*24); h=n//2; idx+=list(range(h))+list(range(h-1,-1,-1))
    return idx
if __name__=='__main__':
    cuts=json.load(open(sys.argv[1])); idx=index_map(cuts); vid=frames(sys.argv[2]); print('lesson frames',len(vid),'mapped',len(idx))
    if sys.argv[3]=='sample':
        # the widest mouths and the blink frames, before and after
        picks=[i for i,j in enumerate(idx) if j in (16,22,28)][:3]+[ (round(cuts[k][0]*24)+12) for k in ('g_in_words','g_ok3','t_hello','s_intro')]
        rows=[]
        for i in picks:
            a=vid[i]; b=narrow(open_eyes(a,idx[i]) if idx[i] in BLINK else a, idx[i])
            rows.append(np.hstack([a[130:330,160:380],b[130:330,160:380]]))
        cv2.imwrite('sample.png',np.vstack([np.hstack(rows[:4]),np.hstack(rows[4:]+[rows[-1]]*(4-len(rows[4:])))]))
    else:
        import subprocess
        def writer(path):
            return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p',path],stdin=subprocess.PIPE)
        w=writer(sys.argv[3])
        for i,f in enumerate(vid):
            j=idx[min(i,len(idx)-1)]; w.stdin.write(narrow(open_eyes(f,j) if j in BLINK else f, j).tobytes())
        w.stdin.close(); w.wait()
        # the resting loop: the first frames of the body video, eyes open, played forward and back three times, with one quick blink
        def inv(M): A=np.vstack([M,[0,0,1]]); return np.linalg.inv(A)
        def eyes_from(img,j,k):
            """Puts the eyes of source frame k on a picture whose head is where it is in source frame j."""
            M=(np.vstack([T[j],[0,0,1]])@inv(T[k]))[:2].astype(np.float32)
            warped=cv2.warpAffine(src[k],M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
            mk=cv2.warpAffine(EM,T[k],(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)       # where the eyes are in frame k
            m=cv2.warpAffine(mk,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)[...,None]
            return (img*(1-m)+warped*m).astype(np.uint8)
        idle=[v for v in vid[:40]]                                   # the idle clip is the first of the lesson: 20 frames forward, 20 back
        seq=[]
        for rep in range(3):
            for i,f in enumerate(idle):
                j=idx[i]; g2=narrow(open_eyes(f,j) if j in BLINK else f, j)
                if rep==1 and 18<=i<=21:                              # one quick blink, once in the five seconds of the loop
                    g2=narrow(eyes_from(open_eyes(f,j),j,10 if i in (18,21) else 16),j)
                seq.append(g2)
        w=writer(sys.argv[4])
        for f in seq: w.stdin.write(f.tobytes())
        w.stdin.close(); w.wait(); print('written', len(vid), 'frames and an idle loop of', len(seq))
