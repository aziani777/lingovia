"""Rebuilds a filmed lesson on a calm stretch of the tutor's body video.
The lip sync was rendered on frames that start with a long slow blink and a nod. Here only the MOUTH of each rendered picture is kept:
it is carried onto body frames taken from a calm stretch (eyes open, no nod), drawn a little narrower on the way.
Every clip still starts and ends on the same picture (frame F of the source), and the resting loop holds one quick natural blink."""
import cv2, numpy as np, json, sys, subprocess, importlib.util
spec=importlib.util.spec_from_file_location('fix','' + __import__('os').path.join(__import__('os').path.dirname(__file__), 'track.py') + ''); _a=sys.argv; sys.argv=['x']
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); sys.argv=_a
src,TM,H,W,MOUTH=m.src,m.TM,m.H,m.W,m.MOUTH
F,SPAN,K=89,26,0.86                       # first frame of the calm stretch, its length, and how much narrower the mouth is drawn
def A3(M): return np.vstack([M,[0,0,1]]).astype(np.float64)
S=np.array([[K,0,MOUTH[0]*(1-K)],[0,1,0],[0,0,1]],np.float64)        # squeeze sideways around the mouth, in frame-0 coordinates
mask0=np.zeros((H,W),np.float32); cv2.ellipse(mask0,MOUTH,(52,31),0,0,360,1,-1); mask0=cv2.GaussianBlur(mask0,(0,0),6)
def body(d):
    """The body frame for a picture d frames away from the nearer end of its clip: forward along the calm stretch, then back, and so on."""
    p=d%(2*SPAN); return F+(p if p<=SPAN else 2*SPAN-p)
def put(render,j,b):
    """The mouth of a rendered picture (head as in source frame j) carried onto source frame b."""
    M=(A3(TM[b])@S@np.linalg.inv(A3(TM[j])))[:2]
    mouth=cv2.warpAffine(render,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    mk=cv2.warpAffine(mask0,(A3(TM[b])@S)[:2],(W,H),flags=cv2.INTER_LINEAR)[...,None]
    return (src[b]*(1-mk)+mouth*mk).astype(np.uint8)
def writer(path):
    return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p',path],stdin=subprocess.PIPE)
if __name__=='__main__':
    cuts=json.load(open(sys.argv[1])); vid=m.frames(sys.argv[2]); out=[]
    i=0
    for k,(t,L) in cuts.items():
        n=round(L*24); h=n//2
        for q in range(n):
            j=q if q<h else n-1-q; d=min(q,n-1-q)
            out.append((i,j,body(d),k)); i+=1
    if sys.argv[3]=='sample':
        picks=[x for x in out if x[3] in ('g_in_words','t_hello','s_intro','g_ok3')]
        sel=[picks[z] for z in (14,30,46,70,96,120,150,200) if z<len(picks)]
        cv2.imwrite('comp.png',np.vstack([np.hstack([vid[i][130:330,160:380] for i,j,b,k in sel]),np.hstack([put(vid[i],j,b)[130:330,160:380] for i,j,b,k in sel])]))
    else:
        w=writer(sys.argv[3])
        for i,j,b,k in out: w.stdin.write((src[b] if k=='idle' else put(vid[i],j,b)).tobytes())
        w.stdin.close(); w.wait()
        loop=[body(d) for d in list(range(SPAN+1))+list(range(SPAN-1,-1,-1))]*2+[88,87,86,85,85,86,87,88,89]
        w=writer(sys.argv[4])
        for b in loop: w.stdin.write(src[b].tobytes())
        w.stdin.close(); w.wait(); print('written',len(out),'frames; resting loop',len(loop),'frames')
